#!/usr/bin/env python3
"""
CRDC Data Hub Test Runner launcher: picks a free localhost port, starts the Flask app
in ui/app.py, waits until /status responds, then opens the default browser.

Usage from repo root: python launcher.py
Requires Flask: pip install -e ".[ui]"
"""
from __future__ import annotations

import importlib.util
import json
import os
import signal
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
import webbrowser
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
UI_APP = PROJECT_ROOT / "ui" / "app.py"
DEFAULT_PORT = 5678


def _port_free(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.2)
        return s.connect_ex(("127.0.0.1", port)) != 0


def _find_port(start: int = DEFAULT_PORT) -> int:
    port = start
    while not _port_free(port):
        print(f"Port {port} in use, trying {port + 1}…")
        port += 1
    return port


def _wait_for_server(url: str, timeout: float = 20.0) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            urllib.request.urlopen(f"{url}/status", timeout=1)
            return True
        except Exception:
            time.sleep(0.25)
    return False


def _stop_active_run(url: str, timeout: float = 20.0) -> None:
    """Ask Flask to stop pytest before the launcher kills the server.

    Flask and pytest each run in their own session, so closing the terminal
    only signals the launcher. This POST still reaches Flask and stops the
    test process group.
    """
    try:
        with urllib.request.urlopen(f"{url}/status", timeout=2) as resp:
            data = json.loads(resp.read().decode())
    except (OSError, urllib.error.URLError, json.JSONDecodeError, TimeoutError):
        return
    if data.get("status") != "running" or not data.get("run_id"):
        return
    req = urllib.request.Request(f"{url}/stop/{data['run_id']}", method="POST", data=b"")
    try:
        urllib.request.urlopen(req, timeout=timeout)
    except (OSError, urllib.error.URLError, TimeoutError):
        pass
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(f"{url}/status", timeout=2) as resp:
                data = json.loads(resp.read().decode())
            if data.get("status") != "running":
                return
        except (OSError, urllib.error.URLError, json.JSONDecodeError, TimeoutError):
            return
        time.sleep(0.25)


def _check_flask() -> None:
    if importlib.util.find_spec("flask") is None:
        print(
            "\nFlask is not installed. From the project root with the venv active:\n"
            "  pip install -e \".[ui]\"\n"
        )
        sys.exit(1)


def main() -> None:
    os.chdir(PROJECT_ROOT)
    _check_flask()
    port = _find_port()
    url = f"http://localhost:{port}"
    python = sys.executable
    env = os.environ.copy()
    env["FLASK_APP"] = str(UI_APP)
    env["FLASK_ENV"] = "production"
    cmd = [
        python,
        "-m",
        "flask",
        "--app",
        str(UI_APP),
        "run",
        "--port",
        str(port),
        "--no-reload",
        "--with-threads",
    ]
    print(f"Starting CRDC Data Hub Test Runner on {url} …")
    popen_kwargs: dict = {
        "cwd": str(PROJECT_ROOT),
        "env": env,
        "stdout": sys.stdout,
        "stderr": sys.stderr,
    }
    if sys.platform == "win32":
        popen_kwargs["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP
    else:
        popen_kwargs["start_new_session"] = True
    server = subprocess.Popen(cmd, **popen_kwargs)

    def _shutdown(signum=None, frame=None):
        print("\nShutting down…")
        _stop_active_run(url)
        server.terminate()
        try:
            server.wait(timeout=5)
        except subprocess.TimeoutExpired:
            server.kill()
        sys.exit(0)

    signal.signal(signal.SIGINT, _shutdown)
    if hasattr(signal, "SIGTERM"):
        signal.signal(signal.SIGTERM, _shutdown)
    if hasattr(signal, "SIGHUP"):
        signal.signal(signal.SIGHUP, _shutdown)
    if hasattr(signal, "SIGBREAK"):
        signal.signal(signal.SIGBREAK, _shutdown)

    if _wait_for_server(url):
        print(f"Server ready → opening {url}")
        webbrowser.open(url)
    else:
        print(f"Server did not respond in time. Open {url} manually.")
    try:
        server.wait()
    except KeyboardInterrupt:
        _shutdown()


if __name__ == "__main__":
    main()
