"""Katalon: Test Cases/CRDC/AuxiliaryTests/TC11_MongoDBQuerySubmissions

`hub` starts signed in as Submitter.
Katalon TC11 was a POC (isRun=false) against a hardcoded Stage submission id.
This port creates a Data Submission, then finds that document in DocumentDB.

Skipped when MongoUri / MongoDatabase are empty so the rest of Auxiliary still runs.
If they are set, a connection or query miss is a failure.

Flow:
  1. Open Data Submissions
  2. Create a New GC metadata-only submission for the autoQA study
  3. Read the submission UUID from the page URL
  4. find_one in the submissions collection by _id
  5. Close the Mongo client
"""

from __future__ import annotations

import logging

import pytest

from crdc_pw.hub import Hub
from crdc_pw.pages.data_submission_details import (
    DS_AUTOMATION_STUDY_CREATE,
    DataSubmissionDetailPage,
)
from crdc_pw.pages.data_submissions_list import DataSubmissionsListPage
from crdc_pw.utils.mongo import Mongo, skip_if_mongo_unset

log = logging.getLogger("crdc_pw.tc11")

pytestmark = [pytest.mark.CRDC_Auxiliary, pytest.mark.CRDC_Parallel]

@pytest.mark.parametrize("hub", ["Submitter"], indirect=True)
def test_TC11_MongoDBQuerySubmissions(hub: Hub) -> None:
    skip_if_mongo_unset(hub.settings)  # skip before a submission is created

    ds_list = DataSubmissionsListPage(hub)
    detail = DataSubmissionDetailPage(hub)

    # 1. Open Data Submissions
    ds_list.open()

    # 2. Create a New GC metadata-only data submission
    submission_name = ds_list.create_data_submission(
        "New", "metadata only", "GC", DS_AUTOMATION_STUDY_CREATE
    )
    log.info("Created submission %s", submission_name)

    # 3. Submission UUID from the Hub URL
    submission_id = detail.submission_id_from_url()

    # 4. DocumentDB: the new row in submissions.
    # Assert here, not a mongo.py verify_*. Katalon verifyRecordReturned was only this POC
    # plus delete-submission (a different query). Later CLI/PBAC ports need count, not this lookup.
    with Mongo(hub.settings) as mongo:
        doc = mongo.find_one("submissions", {"_id": submission_id})
        assert doc is not None, f"No submissions document for _id={submission_id}"
        stored_name = doc.get("name")
        if stored_name is not None:
            assert stored_name == submission_name, (
                f"submissions.name mismatch for {submission_id}: "
                f"expected {submission_name!r}, got {stored_name!r}"
            )
        log.info("Found submissions document _id=%s name=%s", submission_id, stored_name)
