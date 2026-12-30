"""MongoDB / DocumentDB oracle (Katalon DatabaseUtils find, count and aggregate).

URI and database name come from the profile yaml (MongoUri, MongoDatabase).
pymongo honors tlsCAFile on the URI; copy G_MongoUri from the Katalon profile as-is.
Tests assert against query results; this module does not verify.
"""

from __future__ import annotations

import logging
from collections.abc import Mapping
from typing import Any

import pytest
from pymongo import MongoClient

from crdc_pw.config import Settings

log = logging.getLogger("crdc_pw.mongo")

# MongoQueries.xlsx → Pipelines → ReleaseStudies. Keep the latest study record
# even when its status is Deleted, matching the Katalon Data Explorer query.
RELEASE_STUDIES: list[dict[str, Any]] = [
    {"$match": {
        "nodeType": "study",
        "status": {"$in": ["Released", "Deleted"]},
        "studyID": {"$exists": True},
        "dataCommons": {"$in": ["CDS", "CTDC", "ICDC"]},
    }},
    {"$sort": {"updatedAt": 1}},
    {"$group": {
        "_id": "$studyID",
        "submissionID": {"$last": "$_id"},
        "status": {"$last": "$status"},
        "updatedAt": {"$last": "$updatedAt"},
        "dataCommons": {"$last": "$dataCommons"},
    }},
    {"$lookup": {"from": "approvedStudies", "localField": "_id", "foreignField": "_id", "as": "studyDetails"}},
    {"$unwind": "$studyDetails"},
    {"$project": {
        "_id": 1,
        "submissionID": 1,
        "status": 1,
        "updatedAt": 1,
        "dataCommons": 1,
        "studyName": "$studyDetails.studyName",
        "studyAbbreviation": "$studyDetails.studyAbbreviation",
    }},
    {"$sort": {"studyAbbreviation": 1}},
]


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

    def aggregate(self, collection: str, pipeline: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Read all aggregation results before the client context closes."""
        documents = list(self._db[collection].aggregate(pipeline))
        log.info("aggregate(%s) returned %d documents", collection, len(documents))
        return documents

    def count_data_records(self, submission_id: str) -> int:
        """How many dataRecords documents have this submissionID (Katalon verifyRecordsExistInMongoForSubmission)."""
        return self.count("dataRecords", {"submissionID": submission_id})

    def close(self) -> None:
        self._client.close()

    def __enter__(self) -> Mongo:
        return self

    def __exit__(self, *args: object) -> None:
        self.close()
