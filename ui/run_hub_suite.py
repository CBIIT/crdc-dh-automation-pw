#!/usr/bin/env python3
"""EnableAll wrap for the local UI (same order as ci/run_suite.sh, no JUnit XML).

Smoke and other Hub markers: EnableAll, suite, EnableAll restore.
PBAC with no extra args: EnableAll, suite (the suite already ends with EnableAll).
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys

FORCED = ["--tracing=off", "-n", "0"]


def _pytest(args: list[str]) -> int:
    cmd = [sys.executable, "-m", "pytest", *args, *FORCED]
    print(" ".join(cmd), flush=True)
    return subprocess.run(cmd).returncode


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
    setup_rc = _pytest(["-m", "CRDC_PBAC", "-k", "EnableAllPermissions", *extra])
    if setup_rc != 0:
        print("Suite setup failed; not running the suite.", file=sys.stderr, flush=True)
        return setup_rc

    print(f"== Suite: {args.marker} ==", flush=True)
    suite_rc = _pytest(["-m", args.marker, *extra])

    restore_needed = args.marker != "CRDC_PBAC"
    restore_rc = 0
    if restore_needed:
        print("== Restore: EnableAllPermissions ==", flush=True)
        restore_rc = _pytest(["-m", "CRDC_PBAC", "-k", "EnableAllPermissions", *extra])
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
