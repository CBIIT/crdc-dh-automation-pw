"""No-browser checks for the UI EnableAll JUnit gate (ci/run_suite.sh parity)."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

pytestmark = pytest.mark.unit

_ROOT = Path(__file__).resolve().parents[2]


def _load_run_hub_suite():
    path = _ROOT / "ui" / "run_hub_suite.py"
    spec = importlib.util.spec_from_file_location("run_hub_suite", path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


run_hub_suite = _load_run_hub_suite()


def _write_junit(path: Path, body: str) -> Path:
    path.write_text(
        f'<?xml version="1.0" encoding="utf-8"?><testsuite>{body}</testsuite>\n',
        encoding="utf-8",
    )
    return path


def test_check_permissions_junit_accepts_a_single_passed_case(tmp_path: Path) -> None:
    xml = _write_junit(
        tmp_path / "ok.xml",
        '<testcase classname="tests.SuiteSetup.test_EnableAllPermissions" '
        'name="test_EnableAllPermissions"/>',
    )
    assert run_hub_suite.check_permissions_junit(xml) is None


def test_check_permissions_junit_rejects_skipped(tmp_path: Path) -> None:
    xml = _write_junit(
        tmp_path / "skip.xml",
        '<testcase classname="t" name="test_EnableAllPermissions">'
        '<skipped message="Missing MasterEmail"/></testcase>',
    )
    err = run_hub_suite.check_permissions_junit(xml)
    assert err is not None
    assert "skipped" in err


def test_check_permissions_junit_rejects_failure_and_wrong_count(tmp_path: Path) -> None:
    failed = _write_junit(
        tmp_path / "fail.xml",
        '<testcase classname="t" name="test_EnableAllPermissions">'
        "<failure>boom</failure></testcase>",
    )
    assert "failure" in (run_hub_suite.check_permissions_junit(failed) or "")

    empty = _write_junit(tmp_path / "empty.xml", "")
    assert "found 0" in (run_hub_suite.check_permissions_junit(empty) or "")
