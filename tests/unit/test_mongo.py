"""No-browser checks for the DocumentDB helper. Does not open a Mongo connection."""

from __future__ import annotations

from pathlib import Path

import pytest

from crdc_pw.config import load_settings
from crdc_pw.utils.mongo import Mongo, skip_if_mongo_unset


def _settings(tmp_path: Path, **keys: str):
    dest = tmp_path / "config"
    dest.mkdir()
    lines = ["name: qa\n", "base_url: https://hub-qa.datacommons.cancer.gov/\n"]
    for key, value in keys.items():
        lines.append(f"{key}: {value}\n")
    (dest / "qa.yaml").write_text("".join(lines), encoding="utf-8")
    return load_settings(profile="qa", root=tmp_path)


@pytest.mark.unit
def test_skip_if_mongo_unset_skips_when_empty(tmp_path: Path) -> None:
    settings = _settings(tmp_path)
    with pytest.raises(pytest.skip.Exception, match="MongoUri / MongoDatabase empty"):
        skip_if_mongo_unset(settings)


@pytest.mark.unit
def test_skip_if_mongo_unset_skips_when_only_uri(tmp_path: Path) -> None:
    settings = _settings(tmp_path, MongoUri="mongodb://example")
    with pytest.raises(pytest.skip.Exception, match="MongoUri / MongoDatabase empty"):
        skip_if_mongo_unset(settings)


@pytest.mark.unit
def test_skip_if_mongo_unset_passes_when_set(tmp_path: Path) -> None:
    settings = _settings(tmp_path, MongoUri="mongodb://example", MongoDatabase="crdc-datahub")
    skip_if_mongo_unset(settings)


@pytest.mark.unit
def test_mongo_raises_when_unset(tmp_path: Path) -> None:
    settings = _settings(tmp_path)
    with pytest.raises(AssertionError, match="MongoUri / MongoDatabase empty"):
        Mongo(settings)
