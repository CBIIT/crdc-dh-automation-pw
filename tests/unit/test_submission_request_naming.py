"""Guards SR study/program suffixes for parallel-safe create (no Hub)."""

from __future__ import annotations

import re

import pytest

from crdc_pw.pages.submission_request_form import _stamp

pytestmark = pytest.mark.unit

_STAMP_PATTERN = re.compile(r"^\d{1,2}-\d{1,2}-\d{4}-\d{2}-\d{2}-\d{2}-[0-9A-F]{4}$")


def test_stamp_format() -> None:
    """Suffix keeps Katalon date plus seconds and four hex (parallel workers)."""
    stamp = _stamp()
    assert _STAMP_PATTERN.match(stamp)


def test_stamp_unique() -> None:
    """Two calls in the same second should not collide."""
    assert _stamp() != _stamp()
