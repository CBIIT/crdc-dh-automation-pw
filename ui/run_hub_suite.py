#!/usr/bin/env python3
"""EnableAll wrap for the local UI (same order as ci/run_suite.sh).

Smoke and other Hub markers: EnableAll, suite, EnableAll restore.
PBAC with no extra args: EnableAll, suite (the suite already ends with EnableAll).

EnableAll must run and pass. Pytest exits 0 when the test is skipped (for example
Master credentials missing), so each EnableAll run writes JUnit XML and is checked
the same way ci/run_suite.sh checks it.
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

FORCED = ["--tracing=off", "-n", "0"]
PROJECT_ROOT = Path(__file__).resolve().parent.parent
REPORTS_DIR = PROJECT_ROOT / "reports"


def check_permissions_junit(path: Path) -> str | None:
    """Return an error if EnableAll did not run exactly once and pass; else None.

    Same rules as ci/run_suite.sh check_permissions_junit: skipped, failed, or
    errored counts as not passed.
    """
    try:
        cases = ET.parse(path).getroot().findall(".//testcase")
    except (OSError, ET.ParseError) as exc:
        return f"Cannot read {path}: {exc}"
    if len(cases) != 1:
        return f"Expected exactly 1 EnableAllPermissions test in {path}, found {len(cases)}"
    case = cases[0]
    for tag in ("skipped", "failure", "error"):
        if case.find(tag) is not None:
            return (
                f"EnableAllPermissions did not pass ({tag}) in {path}; "
                "see the pytest output above"
            )
    return None


def _pytest(args: list[str]) -> int:
    cmd = [sys.executable, "-m", "pytest", *args, *FORCED]
    print(" ".join(cmd), flush=True)
    return subprocess.run(cmd, cwd=str(PROJECT_ROOT)).returncode


def _enable_all(extra: list[str], junit_name: str) -> int:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    junit = REPORTS_DIR / junit_name
    rc = _pytest(
        [
            "-m",
            "CRDC_PBAC",
            "-k",
            "EnableAllPermissions",
            f"--junitxml={junit}",
            *extra,
        ]
    )
    if rc != 0:
        return rc
    err = check_permissions_junit(junit)
    if err:
        print(err, file=sys.stderr, flush=True)
        return 1
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Run a Hub suite with EnableAll setup/restore.")
    parser.add_argument("marker", help="pytest marker (e.g. CRDC_Smoke, CRDC_PBAC)")
    parser.add_argument(
        "--headed",
        action="store_true",
        help="Pass --headed to pytest (watch the browser)",
    )
    args = parser.parse_args()
    extra = ["--headed"] if args.headed else []

    print(f"Profile: {os.environ.get('CRDC_PROFILE', 'qa')}  Suite marker: {args.marker}", flush=True)

    print("== Suite setup: EnableAllPermissions ==", flush=True)
    setup_rc = _enable_all(extra, "ui-junit-setup.xml")
    if setup_rc != 0:
        print("Suite setup failed; not running the suite.", file=sys.stderr, flush=True)
        return setup_rc

    print(f"== Suite: {args.marker} ==", flush=True)
    suite_rc = _pytest(["-m", args.marker, *extra])

    restore_needed = args.marker != "CRDC_PBAC"
    restore_rc = 0
    if restore_needed:
        print("== Restore: EnableAllPermissions ==", flush=True)
        restore_rc = _enable_all(extra, "ui-junit-restore.xml")
        if restore_rc != 0:
            print(
                "Restoring permissions after the suite FAILED; "
                "shared users may be left with unchecked permissions.",
                file=sys.stderr,
                flush=True,
            )

    if suite_rc != 0:
        return suite_rc
    return restore_rc


if __name__ == "__main__":
    raise SystemExit(main())
