"""No-browser checks for the local test-runner Flask helpers (cmd build, collect parse, nodeid)."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

pytest.importorskip("flask")

pytestmark = pytest.mark.unit

_ROOT = Path(__file__).resolve().parents[2]
_NODE = (
    "tests/DataSubmissions/GC/CRDCDH-1405/"
    "test_TC102_CRDCDH-1405_CLIBatchVerificationInUIDataFiles.py"
    "::test_TC102_CRDCDH_1405_CLIBatchVerificationInUIDataFiles[Submitter]"
)


def _load_ui_app():
    path = _ROOT / "ui" / "app.py"
    spec = importlib.util.spec_from_file_location("ui_app", path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


ui_app = _load_ui_app()


def test_build_cmd_unit_all_has_no_wrap_or_tracing() -> None:
    cmd = ui_app._build_cmd("unit", False)
    assert cmd[1:6] == ["-m", "pytest", "tests/unit", "-m", "unit"]
    assert "-n" in cmd and "0" in cmd
    assert "--tracing=off" not in cmd
    assert "run_hub_suite.py" not in " ".join(cmd)


def test_build_cmd_unit_appends_nodeid() -> None:
    nodeid = "tests/unit/test_mongo.py::test_mongo_count_data_records_filters_by_submission_id"
    cmd = ui_app._build_cmd("unit", True, nodeid)
    assert cmd[-1] == nodeid
    assert "--headed" not in cmd
    assert cmd[1:5] == ["-m", "pytest", "-m", "unit"]
    assert "tests/unit" not in cmd


def test_build_cmd_dataval_nodeid_drops_the_suite_directory() -> None:
    nodeid = "tests/DataValidation/GC/CRDCDH-686-Partial/foo.tsv::TC03[Submitter]"
    cmd = ui_app._build_cmd("dataval", False, nodeid)
    assert cmd[-1] == nodeid
    assert "tests/DataValidation" not in cmd
    assert cmd[1:5] == ["-m", "pytest", "-m", "CRDC_DataValidation_Excel"]


def test_build_cmd_datafileupload_headed_no_wrap() -> None:
    cmd = ui_app._build_cmd("datafileupload", True)
    assert cmd[1:5] == ["-m", "pytest", "-m", "CRDC_DataFileUpload"]
    assert cmd[-1] == "--headed"
    assert "--tracing=off" in cmd
    assert "run_hub_suite.py" not in " ".join(cmd)


def test_build_cmd_datafileupload_nodeid_is_last() -> None:
    cmd = ui_app._build_cmd("datafileupload", True, _NODE)
    assert cmd[-1] == _NODE
    assert "--headed" in cmd
    assert "run_hub_suite.py" not in " ".join(cmd)


def test_build_cmd_parallel_all_uses_xdist() -> None:
    """Parallel All is the only launcher suite that starts four workers."""
    cmd = ui_app._build_cmd("parallel", False)
    assert cmd[1:5] == ["-m", "pytest", "-m", "CRDC_Parallel"]
    assert cmd[5:9] == ["-n", "4", "--dist", "loadfile"]
    assert "run_hub_suite.py" not in " ".join(cmd)


def test_build_cmd_parallel_nodeid_stays_serial() -> None:
    """One Parallel node from the dropdown does not start xdist."""
    cmd = ui_app._build_cmd("parallel", True, _NODE)
    assert cmd[1:5] == ["-m", "pytest", "-m", "CRDC_Parallel"]
    n_at = cmd.index("-n")
    assert cmd[n_at : n_at + 2] == ["-n", "0"]
    assert "--dist" not in cmd
    assert cmd[-1] == _NODE
    assert "--headed" in cmd
    assert "run_hub_suite.py" not in " ".join(cmd)


def test_build_cmd_serial_all_uses_enableall_wrap() -> None:
    """Serial All is the Hub remainder and wraps EnableAll (PBAC is in the set)."""
    cmd = ui_app._build_cmd("serial", False)
    assert cmd[-1] == ui_app.SERIAL_MARKER
    assert cmd[-2].endswith("run_hub_suite.py")


def test_build_cmd_serial_nodeid_skips_wrap() -> None:
    """One Serial node from the dropdown does not wrap EnableAll and stays -n 0."""
    cmd = ui_app._build_cmd("serial", True, _NODE)
    assert "run_hub_suite.py" not in " ".join(cmd)
    assert cmd[1:5] == ["-m", "pytest", "-m", ui_app.SERIAL_MARKER]
    n_at = cmd.index("-n")
    assert cmd[n_at : n_at + 2] == ["-n", "0"]
    assert "--dist" not in cmd
    assert cmd[-1] == _NODE
    assert "--headed" in cmd


def test_collect_cmd_serial_uses_the_remainder_expression() -> None:
    cmd = ui_app._collect_cmd("serial")
    assert cmd[1:] == ["-m", "pytest", "-m", ui_app.SERIAL_MARKER, "--collect-only", "-q"]


def test_build_cmd_smoke_all_uses_enableall_wrap() -> None:
    cmd = ui_app._build_cmd("smoke", False)
    assert cmd[-1] == "CRDC_Smoke"
    assert cmd[-2].endswith("run_hub_suite.py")


def test_build_cmd_smoke_nodeid_skips_wrap() -> None:
    cmd = ui_app._build_cmd("smoke", True, _NODE)
    assert "run_hub_suite.py" not in " ".join(cmd)
    assert cmd[1:5] == ["-m", "pytest", "-m", "CRDC_Smoke"]
    assert cmd[-1] == _NODE
    assert "--headed" in cmd
    assert "--tracing=off" in cmd


def test_build_cmd_pbac_all_uses_wrap_pbac_nodeid_does_not() -> None:
    all_cmd = ui_app._build_cmd("pbac", False)
    assert all_cmd[-1] == "CRDC_PBAC"
    assert all_cmd[-2].endswith("run_hub_suite.py")
    one = ui_app._build_cmd("pbac", False, _NODE)
    assert "run_hub_suite.py" not in " ".join(one)
    assert one[-1] == _NODE


def test_build_cmd_dsflow_all_uses_enableall_wrap() -> None:
    cmd = ui_app._build_cmd("dsflow", False)
    assert cmd[-1] == "CRDC_DSFlow"
    assert cmd[-2].endswith("run_hub_suite.py")


def test_build_cmd_ctdc_all_uses_enableall_wrap() -> None:
    cmd = ui_app._build_cmd("ctdc", False)
    assert cmd[-1] == "CRDC_CTDCSuite"
    assert cmd[-2].endswith("run_hub_suite.py")


def test_build_cmd_dsflow_nodeid_skips_wrap() -> None:
    cmd = ui_app._build_cmd("dsflow", True, _NODE)
    assert "run_hub_suite.py" not in " ".join(cmd)
    assert cmd[1:5] == ["-m", "pytest", "-m", "CRDC_DSFlow"]
    assert cmd[-1] == _NODE
    assert "--headed" in cmd
    assert "--tracing=off" in cmd


def test_normalize_nodeid_blank_is_all() -> None:
    assert ui_app._normalize_nodeid(None) is None
    assert ui_app._normalize_nodeid("") is None
    assert ui_app._normalize_nodeid("   ") is None


def test_normalize_nodeid_rejects_flags_and_non_tests_paths() -> None:
    with pytest.raises(ValueError, match="must not start with -"):
        ui_app._normalize_nodeid("-m CRDC_Smoke")
    with pytest.raises(ValueError, match="must start with tests/"):
        ui_app._normalize_nodeid("foo.py::test_x")
    with pytest.raises(ValueError, match="must include ::"):
        ui_app._normalize_nodeid("tests/unit/test_mongo.py")
    with pytest.raises(ValueError, match="single line"):
        ui_app._normalize_nodeid("tests/a.py::t\n--foo")


def test_normalize_nodeid_accepts_a_collected_node() -> None:
    assert ui_app._normalize_nodeid(f"  {_NODE}  ") == _NODE


def test_parse_collect_output_keeps_nodeids_and_drops_summary() -> None:
    output = (
        "tests/unit/test_mongo.py::test_a\n"
        "tests/unit/test_cli_uploader.py::test_b[case]\n"
        "\n"
        "12 tests collected in 0.40s\n"
    )
    rows = ui_app._parse_collect_output(output)
    assert [row["nodeid"] for row in rows] == [
        "tests/unit/test_mongo.py::test_a",
        "tests/unit/test_cli_uploader.py::test_b[case]",
    ]
    assert rows[0]["label"] == "test_mongo.py::test_a"
    assert rows[1]["label"] == "test_cli_uploader.py::test_b[case]"


def test_collect_cmd_uses_the_suite_marker() -> None:
    cmd = ui_app._collect_cmd("datafileupload")
    assert cmd[1:] == ["-m", "pytest", "-m", "CRDC_DataFileUpload", "--collect-only", "-q"]


def test_get_tests_unknown_suite_is_400() -> None:
    client = ui_app.app.test_client()
    res = client.get("/tests?suite=nope")
    assert res.status_code == 400
    assert "Unknown suite" in res.get_json()["error"]


def test_get_tests_unknown_env_is_400() -> None:
    client = ui_app.app.test_client()
    res = client.get("/tests?suite=unit&env=prod")
    assert res.status_code == 400
    assert "Unknown environment" in res.get_json()["error"]


def test_get_tests_returns_mocked_collect(monkeypatch: pytest.MonkeyPatch) -> None:
    seen: dict[str, str] = {}

    def fake_collect(suite: str, profile: str = "qa") -> list[dict[str, str]]:
        seen["suite"] = suite
        seen["profile"] = profile
        return [{"nodeid": _NODE, "label": "file.py::test_x[Submitter]"}]

    monkeypatch.setattr(ui_app, "collect_tests", fake_collect)
    client = ui_app.app.test_client()
    res = client.get("/tests?suite=datafileupload&env=qa2")
    assert res.status_code == 200
    body = res.get_json()
    assert body["tests"][0]["nodeid"] == _NODE
    assert seen == {"suite": "datafileupload", "profile": "qa2"}


def test_run_rejects_nodeid_that_starts_with_dash() -> None:
    client = ui_app.app.test_client()
    res = client.post(
        "/run",
        json={"env": "qa", "suite": "unit", "headed": False, "nodeid": "-m CRDC_Smoke"},
    )
    assert res.status_code == 400
    assert "must not start with -" in res.get_json()["error"]
