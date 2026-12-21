"""No-browser checks for the DocumentDB helper. Does not open a Mongo connection.

Flow (this file):
  1. skip_if_mongo_unset / Mongo() when URI or database is empty
  2. Fake MongoClient: find_one forwards collection and query, returns a dict or None
  3. Fake MongoClient: count forwards collection and optional filter
  4. Fake MongoClient: count_data_records queries dataRecords by submissionID
  5. Context manager closes the client on success and when find_one raises
"""

from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock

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


def _patch_client(
    monkeypatch: pytest.MonkeyPatch,
    *,
    find_one_result=None,
    find_one_error: Exception | None = None,
    count_documents_result: int | None = None,
    count_documents_error: Exception | None = None,
):
    """Replace pymongo MongoClient with in-memory fakes. Returns (client_cls, client, collection)."""
    collection = MagicMock()
    if find_one_error is not None:
        collection.find_one.side_effect = find_one_error
    else:
        collection.find_one.return_value = find_one_result
    if count_documents_error is not None:
        collection.count_documents.side_effect = count_documents_error
    elif count_documents_result is not None:
        collection.count_documents.return_value = count_documents_result
    database = MagicMock()
    database.__getitem__.return_value = collection
    client = MagicMock()
    client.__getitem__.return_value = database
    client_cls = MagicMock(return_value=client)
    monkeypatch.setattr("crdc_pw.utils.mongo.MongoClient", client_cls)
    return client_cls, client, collection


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


@pytest.mark.unit
def test_mongo_find_one_forwards_query_and_closes(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Configured Mongo uses the yaml URI/database, passes the filter to find_one, and closes."""
    settings = _settings(tmp_path, MongoUri="mongodb://example", MongoDatabase="crdc-datahub")
    found = {"_id": "abc", "name": "auto-test"}
    client_cls, client, collection = _patch_client(monkeypatch, find_one_result=found)

    with Mongo(settings) as mongo:
        got = mongo.find_one("submissions", {"_id": "abc"})

    client_cls.assert_called_once_with("mongodb://example")
    client.__getitem__.assert_called_with("crdc-datahub")
    client.__getitem__.return_value.__getitem__.assert_called_with("submissions")
    collection.find_one.assert_called_once_with({"_id": "abc"})
    assert got == found
    client.close.assert_called_once()


@pytest.mark.unit
def test_mongo_find_one_returns_none(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    settings = _settings(tmp_path, MongoUri="mongodb://example", MongoDatabase="crdc-datahub")
    _patch_client(monkeypatch, find_one_result=None)

    with Mongo(settings) as mongo:
        assert mongo.find_one("submissions", {"_id": "missing"}) is None


@pytest.mark.unit
def test_mongo_closes_when_find_one_raises(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    settings = _settings(tmp_path, MongoUri="mongodb://example", MongoDatabase="crdc-datahub")
    _, client, _ = _patch_client(monkeypatch, find_one_error=RuntimeError("query failed"))

    with pytest.raises(RuntimeError, match="query failed"):
        with Mongo(settings) as mongo:
            mongo.find_one("submissions", {"_id": "abc"})

    client.close.assert_called_once()


@pytest.mark.unit
def test_mongo_count_forwards_filter_and_closes(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Configured Mongo passes {} or the filter to count_documents and closes."""
    settings = _settings(tmp_path, MongoUri="mongodb://example", MongoDatabase="crdc-datahub")
    client_cls, client, collection = _patch_client(monkeypatch)
    collection.count_documents.side_effect = [12, 4, 2]

    with Mongo(settings) as mongo:
        assert mongo.count("approvedStudies") == 12
        assert mongo.count("organization", {"status": "Active"}) == 4
        assert mongo.count("users", {"role": "Federal Lead"}) == 2

    client_cls.assert_called_once_with("mongodb://example")
    assert [c.args[0] for c in collection.count_documents.call_args_list] == [
        {},
        {"status": "Active"},
        {"role": "Federal Lead"},
    ]
    client.close.assert_called_once()


@pytest.mark.unit
def test_mongo_count_data_records_filters_by_submission_id(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    settings = _settings(tmp_path, MongoUri="mongodb://example", MongoDatabase="crdc-datahub")
    _, client, collection = _patch_client(monkeypatch, count_documents_result=3)

    with Mongo(settings) as mongo:
        assert mongo.count_data_records("sub-uuid") == 3

    client.__getitem__.return_value.__getitem__.assert_called_with("dataRecords")
    collection.count_documents.assert_called_once_with({"submissionID": "sub-uuid"})
    client.close.assert_called_once()


@pytest.mark.unit
def test_mongo_closes_when_count_raises(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    settings = _settings(tmp_path, MongoUri="mongodb://example", MongoDatabase="crdc-datahub")
    _, client, _ = _patch_client(monkeypatch, count_documents_error=RuntimeError("count failed"))

    with pytest.raises(RuntimeError, match="count failed"):
        with Mongo(settings) as mongo:
            mongo.count("users")

    client.close.assert_called_once()
