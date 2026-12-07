"""MongoDB / DocumentDB oracle (Katalon DatabaseUtils connect + findOne / countDocuments).

URI and database name come from the profile yaml (MongoUri, MongoDatabase).
pymongo honors tlsCAFile on the URI; copy G_MongoUri from the Katalon profile as-is.
Tests assert against find_one / count return values; this module does not verify.
"""

from __future__ import annotations

import logging
from collections.abc import Mapping
from typing import Any

import pytest
from pymongo import MongoClient

from crdc_pw.config import Settings

log = logging.getLogger("crdc_pw.mongo")


def skip_if_mongo_unset(settings: Settings) -> None:
    """Skip when MongoUri or MongoDatabase is empty so Auxiliary / PBAC still run without DocDB.

    Call this before creating Hub data or editing PBAC. If both are set, connection or query failure is a hard fail.
    """
    if settings.mongo_uri and settings.mongo_database:
        return
    pytest.skip(
        f"MongoUri / MongoDatabase empty in {settings.config_path.name}. "
        "Copy G_MongoUri and G_MongoDatabase from the Katalon profile to query DocumentDB."
    )


class Mongo:
    """One pymongo client. Use as a context manager so the socket is always closed."""

    def __init__(self, settings: Settings) -> None:
        uri = settings.mongo_uri
        db_name = settings.mongo_database
        if not uri or not db_name:
            raise AssertionError(
                f"MongoUri / MongoDatabase empty in {settings.config_path.name}. "
                "Copy G_MongoUri and G_MongoDatabase from the Katalon profile."
            )
        self._client: MongoClient[dict[str, Any]] = MongoClient(uri)
        self._db = self._client[db_name]
        log.info("Connected to MongoDB database %s", db_name)

    def find_one(self, collection: str, query: Mapping[str, Any]) -> dict[str, Any] | None:
        """Return the first matching document, or None."""
        doc = self._db[collection].find_one(dict(query))
        log.info("find_one(%s) returned %s", collection, "1 document" if doc is not None else "null")
        return dict(doc) if doc is not None else None

    def count(self, collection: str, query: Mapping[str, Any] | None = None) -> int:
        """Return how many documents match query (empty filter counts the whole collection)."""
        filt = dict(query) if query else {}
        n = self._db[collection].count_documents(filt)
        log.info("count(%s) = %s", collection, n)
        return n

    def count_data_records(self, submission_id: str) -> int:
        """How many dataRecords documents have this submissionID (Katalon verifyRecordsExistInMongoForSubmission)."""
        return self.count("dataRecords", {"submissionID": submission_id})

    def close(self) -> None:
        self._client.close()

    def __enter__(self) -> Mongo:
        return self

    def __exit__(self, *args: object) -> None:
        self.close()
