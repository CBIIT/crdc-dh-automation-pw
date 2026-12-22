"""
CRDC Data Hub Test Runner — Flask backend for the local web UI.

POST /run starts a pytest (or EnableAll wrap) subprocess with CRDC_PROFILE set.
GET /tests?suite=&env= lists collected pytest node ids for the Test dropdown.
The UI reads Server-Sent Events from /stream/<run_id> for live logs.
/status exposes coarse state; POST /stop/<run_id> signals the process group.
"""
from __future__ import annotations

import atexit
import json
import os
import queue
import signal
import subprocess
import sys
import threading
import time
import uuid
from pathlib import Path

from flask import Flask, Response, jsonify, render_template, request

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PROFILES = ("dev", "qa", "qa2")
SUITE_KEYS = (
    "unit",
    "smoke",
    "auxiliary",
    "pbac",
    "sr",
    "dsflow",
    "datafileupload",
    "dataval",
    "ctdc",
    "parallel",
    "serial",
)
# Live Hub remainder: everything that is not unit and not CRDC_Parallel (no per-file Serial marker).
SERIAL_MARKER = "not unit and not CRDC_Parallel"
# Shared by collect-only and run so the dropdown and pytest see the same marker.
SUITE_PYTEST_ARGS: dict[str, list[str]] = {
    "unit": ["tests/unit", "-m", "unit"],
    "smoke": ["-m", "CRDC_Smoke"],
    "auxiliary": ["-m", "CRDC_Auxiliary"],
    "pbac": ["-m", "CRDC_PBAC"],
    "sr": ["-m", "CRDC_SubmissionRequests"],
    "dsflow": ["-m", "CRDC_DSFlow"],
    "datafileupload": ["-m", "CRDC_DataFileUpload"],
    "dataval": ["tests/DataValidation", "-m", "CRDC_DataValidation_Excel"],
    "ctdc": ["-m", "CRDC_CTDCSuite"],
    "parallel": ["-m", "CRDC_Parallel"],
    "serial": ["-m", SERIAL_MARKER],
}
WRAP_MARKERS = {
    "smoke": "CRDC_Smoke",
    "pbac": "CRDC_PBAC",
    "dsflow": "CRDC_DSFlow",
    "ctdc": "CRDC_CTDCSuite",
    "serial": SERIAL_MARKER,
}
_COLLECT_TIMEOUT_S = 120

app = Flask(__name__)

_state: dict = {
    "run_id": None,
    "status": "idle",
    "exit_code": None,
    "suite": None,
    "env": None,
    "nodeid": None,
    "started_at": None,
    "finished_at": None,
    "process": None,
    "output_queue": None,
    "stage": 0,
    "lock": threading.Lock(),
}


def _profile_yaml(profile: str) -> Path:
    return PROJECT_ROOT / "config" / f"{profile}.yaml"


def _normalize_nodeid(raw: object) -> str | None:
    """Empty means All (the whole suite). A set value is one pytest node id, as a single argv."""
    if raw is None:
        return None
    if not isinstance(raw, str):
        raise ValueError("nodeid must be a string")
    text = raw.strip()
    if not text:
        return None
    if "\n" in text or "\r" in text:
        raise ValueError("nodeid must be a single line")
    if text.startswith("-"):
        raise ValueError("nodeid must not start with -")
    if not text.startswith("tests/"):
        raise ValueError("nodeid must start with tests/")
    if "::" not in text:
        raise ValueError("nodeid must include ::")
    return text


def _node_label(nodeid: str) -> str:
    """Short dropdown text: file basename, function, and [param] if present."""
    path, _, rest = nodeid.partition("::")
    name = Path(path).name
    return f"{name}::{rest}" if rest else name


def _parse_collect_output(output: str) -> list[dict[str, str]]:
    """Turn pytest --collect-only -q stdout into {nodeid, label} rows."""
    tests: list[dict[str, str]] = []
    seen: set[str] = set()
    for line in output.splitlines():
        text = line.strip()
        if not text.startswith("tests/") or "::" not in text:
            continue
        if text in seen:
            continue
        seen.add(text)
        tests.append({"nodeid": text, "label": _node_label(text)})
    return tests


def _marker_only_args(suite_key: str) -> list[str]:
    """-m <marker> from the suite map, without collection directories.

    pytest unions extra paths, so `pytest tests/unit <nodeid>` would still run the whole folder.
    """
    args = SUITE_PYTEST_ARGS[suite_key]
    out: list[str] = []
    i = 0
    while i < len(args):
        if args[i] == "-m" and i + 1 < len(args):
            out.extend(["-m", args[i + 1]])
            i += 2
            continue
        i += 1
    return out


def _pytest_select_args(suite_key: str, nodeid: str | None = None) -> list[str]:
    """Suite collection args, or marker only when running one collected node id."""
    if nodeid:
        return _marker_only_args(suite_key)
    return list(SUITE_PYTEST_ARGS[suite_key])


def _collect_cmd(suite_key: str) -> list[str]:
    return [sys.executable, "-m", "pytest", *SUITE_PYTEST_ARGS[suite_key], "--collect-only", "-q"]


def collect_tests(suite_key: str, profile: str = "qa") -> list[dict[str, str]]:
    """Collected node ids for one suite key. Pytest exit 5 (none collected) is an empty list.

    profile is the UI Environment value (dev/qa/qa2) so collection uses that yaml, not the Flask process env.
    """
    env = os.environ.copy()
    env["CRDC_PROFILE"] = profile
    env["PYTHONUNBUFFERED"] = "1"
    completed = subprocess.run(
        _collect_cmd(suite_key),
        cwd=str(PROJECT_ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=_COLLECT_TIMEOUT_S,
        env=env,
    )
    # 0 = collected; 5 = no tests collected. Other codes are collection errors.
    if completed.returncode not in (0, 5):
        err = (completed.stderr or completed.stdout or "").strip() or f"exit {completed.returncode}"
        raise RuntimeError(err.splitlines()[-1][:300])
    return _parse_collect_output(completed.stdout or "")


def _build_cmd(suite_key: str, headed: bool, nodeid: str | None = None) -> list[str]:
    """Pytest argv for a suite. Smoke/PBAC/DSFlow/Serial All uses the EnableAll wrap; a single node does not."""
    py = sys.executable
    if suite_key in WRAP_MARKERS and not nodeid:
        cmd = [py, str(PROJECT_ROOT / "ui" / "run_hub_suite.py"), WRAP_MARKERS[suite_key]]
        if headed:
            cmd.append("--headed")
        return cmd
    select = _pytest_select_args(suite_key, nodeid)
    workers = (
        ["-n", "4", "--dist", "loadfile"]
        if suite_key == "parallel" and not nodeid
        else ["-n", "0"]
    )
    cmd = [py, "-m", "pytest", *select, *workers]
    if suite_key != "unit":
        cmd.append("--tracing=off")
        if headed:
            cmd.append("--headed")
    if nodeid:
        cmd.append(nodeid)
    return cmd


def _popen_kwargs() -> dict:
    kwargs: dict = {
        "stdout": subprocess.PIPE,
        "stderr": subprocess.STDOUT,
        "cwd": str(PROJECT_ROOT),
        "text": True,
        "bufsize": 1,
    }
    if sys.platform == "win32":
        kwargs["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP
    else:
        kwargs["start_new_session"] = True
    return kwargs


_STOP_WAIT_S = 10


def _stop_process(process: subprocess.Popen) -> None:
    """Stop pytest and Chromium, not only the wrap script.

    POSIX runs use a new session so killpg reaches the group. Windows Stop
    uses taskkill /T because terminate() only kills the wrap PID.
    """
    if process.poll() is not None:
        return
    if sys.platform == "win32":
        subprocess.run(
            ["taskkill", "/PID", str(process.pid), "/T", "/F"],
            capture_output=True,
            check=False,
        )
        try:
            process.wait(timeout=_STOP_WAIT_S)
        except subprocess.TimeoutExpired:
            process.kill()
        return
    try:
        os.killpg(os.getpgid(process.pid), signal.SIGTERM)
    except (ProcessLookupError, PermissionError, OSError):
        try:
            process.terminate()
        except OSError:
            return
    try:
        process.wait(timeout=_STOP_WAIT_S)
        return
    except subprocess.TimeoutExpired:
        pass
    try:
        os.killpg(os.getpgid(process.pid), signal.SIGKILL)
    except (ProcessLookupError, PermissionError, OSError):
        try:
            process.kill()
        except OSError:
            pass
    try:
        process.wait(timeout=5)
    except subprocess.TimeoutExpired:
        pass


def _stop_active_run() -> None:
    with _state["lock"]:
        process = _state.get("process")
        running = _state.get("status") == "running"
    if running and process is not None:
        _stop_process(process)


atexit.register(_stop_active_run)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/status")
def status():
    with _state["lock"]:
        elapsed = None
        if _state["started_at"] is not None:
            end = _state["finished_at"] or time.time()
            elapsed = round(end - _state["started_at"], 1)
        return jsonify({
            "status": _state["status"],
            "run_id": _state["run_id"],
            "exit_code": _state["exit_code"],
            "suite": _state["suite"],
            "env": _state["env"],
            "nodeid": _state["nodeid"],
            "elapsed": elapsed,
            "stage": _state["stage"],
        })


@app.route("/tests")
def tests():
    suite_key = request.args.get("suite", "unit")
    env_key = request.args.get("env", "qa")
    if suite_key not in SUITE_KEYS:
        return jsonify({"error": f"Unknown suite: {suite_key}"}), 400
    if env_key not in PROFILES:
        return jsonify({"error": f"Unknown environment: {env_key}"}), 400
    try:
        items = collect_tests(suite_key, env_key)
    except subprocess.TimeoutExpired:
        return jsonify({"error": "Timed out collecting tests"}), 504
    except (OSError, RuntimeError) as exc:
        return jsonify({"error": str(exc)}), 500
    return jsonify({"tests": items})


@app.route("/run", methods=["POST"])
def run():
    if not request.is_json:
        return jsonify({"error": "Content-Type must be application/json"}), 415
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return jsonify({"error": "Request body must be a JSON object"}), 400
    env_key = body.get("env", "qa")
    suite_key = body.get("suite", "unit")
    headed = bool(body.get("headed"))
    try:
        nodeid = _normalize_nodeid(body.get("nodeid"))
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    if env_key not in PROFILES:
        return jsonify({"error": f"Unknown environment: {env_key}"}), 400
    if suite_key not in SUITE_KEYS:
        return jsonify({"error": f"Unknown suite: {suite_key}"}), 400
    if headed and suite_key == "unit":
        headed = False

    yaml_path = _profile_yaml(env_key)
    if suite_key != "unit" and not yaml_path.is_file():
        return jsonify({
            "error": (
                f"Missing {yaml_path.relative_to(PROJECT_ROOT)}. "
                f"Copy config/{env_key}.yaml.example to config/{env_key}.yaml and fill it in."
            ),
        }), 400

    with _state["lock"]:
        if _state["status"] == "running":
            return jsonify({"error": "A run is already in progress"}), 409

        run_id = str(uuid.uuid4())
        cmd = _build_cmd(suite_key, headed, nodeid)

        env = os.environ.copy()
        env["CRDC_PROFILE"] = env_key
        env["PYTHONUNBUFFERED"] = "1"
        env.pop("PLAYWRIGHT_BROWSERS_PATH", None)

        kwargs = _popen_kwargs()
        kwargs["env"] = env
        process = subprocess.Popen(cmd, **kwargs)

        q: queue.Queue[str | None] = queue.Queue()
        _state.update({
            "run_id": run_id,
            "status": "running",
            "exit_code": None,
            "suite": suite_key,
            "env": env_key,
            "nodeid": nodeid,
            "started_at": time.time(),
            "finished_at": None,
            "process": process,
            "output_queue": q,
            "stage": 0,
        })

    threading.Thread(
        target=_drain_process,
        args=(process, q, run_id),
        daemon=True,
    ).start()

    return jsonify({"run_id": run_id})


@app.route("/stream/<run_id>")
def stream(run_id: str):
    def generate():
        with _state["lock"]:
            current_id = _state["run_id"]
            q = _state["output_queue"]

        if current_id != run_id or q is None:
            yield _sse_event("done", json.dumps({"exit_code": None, "stale": True}))
            return

        while True:
            try:
                item = q.get(timeout=30)
            except queue.Empty:
                yield ": keep-alive\n\n"
                continue

            if item is None:
                with _state["lock"]:
                    ec = _state["exit_code"]
                    stage = _state["stage"]
                yield _sse_event("done", json.dumps({"exit_code": ec, "stage": stage}))
                return

            yield _sse_event("log", json.dumps({"line": item}))

    return Response(
        generate(),
        mimetype="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@app.route("/stop/<run_id>", methods=["POST"])
def stop(run_id: str):
    with _state["lock"]:
        if _state["run_id"] != run_id:
            return jsonify({"error": "Run ID not found"}), 404
        process = _state["process"]
        if process is None or _state["status"] != "running":
            return jsonify({"error": "No active process"}), 409

    _stop_process(process)
    return jsonify({"ok": True})


def _drain_process(process: subprocess.Popen, q: queue.Queue, run_id: str) -> None:
    try:
        for line in process.stdout:  # type: ignore[union-attr]
            q.put(line.rstrip("\n"))
    finally:
        process.wait()
        exit_code = process.returncode
        with _state["lock"]:
            if _state["run_id"] == run_id:
                _state["status"] = "done"
                _state["exit_code"] = exit_code
                _state["finished_at"] = time.time()
                _state["process"] = None
        q.put(None)


def _sse_event(event: str, data: str) -> str:
    return f"event: {event}\ndata: {data}\n\n"
