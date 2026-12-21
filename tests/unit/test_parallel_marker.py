"""Guards that isolation-unsafe Hub tests are not marked CRDC_Parallel.

Excel TSV cases are collected in test_collector.py (no pytestmark on those files).
Do not add CRDC_Parallel there.

Flow:
  1. Read pytestmark from live tests/**/test_*.py (skip tests/unit)
  2. Fail if an excluded path contains CRDC_Parallel
"""

from __future__ import annotations

from pathlib import Path

import pytest

from crdc_pw.locators.loader import repo_root


pytestmark = pytest.mark.unit

_TESTS = repo_root() / "tests"
_MARKER = "CRDC_Parallel"

# Cases with shared permissions, metadata keys, submission state or live table snapshots.
_EXCLUDED_FRAGMENTS = (
    "/Pbac/",
    "test_EnableAllPermissions.py",
    "test_TC03_DSTableSortingVerification.py",
    "test_TC04_DSPaginationVerification.py",
    "CRDCDH-3913",
    "test_TC14_CRDCDH-1804",  # Fixed participant IDs on AutomationQA_Study.
    "test_TC18_CRDCDH-699",  # Shared manifest; concurrent deletion isolation not verified.
    "test_TC16_CRDCDH-1163",
    "test_TC17_CRDCDH-1163",
    "test_TC24_CRDCDH-1394",
    "test_TC25_CRDCDH-1051",
    "test_TC26_CRDCDH-1051",
    "test_TC27_CRDCDH-3138",
    "test_TC40_CRDCDH-1390",
    "test_TC06_CRDCDH-514",
)


def _live_test_files() -> list[Path]:
    """Hub test modules, not unit tests."""
    return sorted(
        path
        for path in _TESTS.rglob("test_*.py")
        if "unit" not in path.parts and path.is_file()
    )


def _is_excluded(path: Path) -> bool:
    posix = path.as_posix()
    return any(fragment in posix for fragment in _EXCLUDED_FRAGMENTS)


def test_excluded_stems_are_not_marked_parallel() -> None:
    """PBAC, leftover Submit/Release, Excel-adjacent leftovers, and list chrome stay serial."""
    marked = [
        str(path.relative_to(repo_root()))
        for path in _live_test_files()
        if _is_excluded(path) and _MARKER in path.read_text(encoding="utf-8")
    ]
    assert marked == [], f"CRDC_Parallel on excluded files: {marked}"


def test_parallel_marker_is_on_at_least_one_first_wave_file() -> None:
    """Scanner is looking at Hub tests, not an empty set."""
    marked = [
        path
        for path in _live_test_files()
        if not _is_excluded(path) and _MARKER in path.read_text(encoding="utf-8")
    ]
    assert marked, "no live test file contains CRDC_Parallel"
