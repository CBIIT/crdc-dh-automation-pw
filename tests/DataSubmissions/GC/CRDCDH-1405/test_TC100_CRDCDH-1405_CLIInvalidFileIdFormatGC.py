"""Katalon: Test Cases/CRDC/DataSubmissions/GC/CRDCDH-1405/TC100_CRDC-1405-CLIInvalidFileIdFormatGC

`hub` starts signed in as Submitter.
No ValidationReport (Katalon generateValidationReport omitted in Playwright port).

Needs SubmitterApiToken in config/<profile>.yaml (the test fails with a clear message when it is
empty) and Python 3.13 or newer for the CLI.

Flow:
  1. Submitter creates a New GC "both" submission; the page is then on it
  2. Upload the data files with the CLI. The manifest has invalid file_id values, so the CLI
     finds invalid files
  3. The CLI's upload report has, for each file, the errors in CRDCDH-1405_TC100/expected/*.tsv
  4. DocumentDB dataRecords count for this submission is 0 (skipped when MongoUri is empty)

Differences from Katalon: it only logged a warning when the CLI output lacked the success lines, and it
did not say so; here the upload is told to expect validation errors, and step 3 is the check.
"""

from __future__ import annotations

import logging

import pytest

from crdc_pw.hub import Hub
from crdc_pw.pages.cli_uploader import require_submitter_token, upload_files_via_cli
from crdc_pw.pages.data_submission_details import (
    DS_AUTOMATION_STUDY_CREATE,
    DataSubmissionDetailPage,
)
from crdc_pw.pages.data_submissions_list import DataSubmissionsListPage
from crdc_pw.utils.cli_verifications import verify_cli_error_messages
from crdc_pw.utils.mongo import Mongo

log = logging.getLogger("crdc_pw.tc1405_100")

TC_NAME = "CRDCDH-1405_TC100"

pytestmark = [pytest.mark.CRDC_DataFileUpload, pytest.mark.CRDC_Regression]


@pytest.mark.parametrize("hub", ["Submitter"], indirect=True)
def test_TC100_CRDCDH_1405_CLIInvalidFileIdFormatGC(hub: Hub) -> None:
    require_submitter_token(hub.settings)  # fail before a submission is created
    ds_list = DataSubmissionsListPage(hub)
    detail = DataSubmissionDetailPage(hub)

    # 1. Submitter: create the submission (the browser is now on it; the CLI step reads its id from the URL)
    ds_list.open()
    submission_name = ds_list.create_data_submission("New", "both", "GC", DS_AUTOMATION_STUDY_CREATE)
    log.info("Created submission %s", submission_name)

    # 2. CLI upload of the data files; the CLI is expected to reject invalid file_id values
    upload = upload_files_via_cli(hub, TC_NAME, "datafile", expect_validation_errors=True)

    # 3. Upload report errors per file vs expected
    verify_cli_error_messages(upload, TC_NAME)

    # 4. No dataRecords for this submission (Katalon verifyNoRecordsInMongoForSubmission)
    submission_id = detail.submission_id_from_url()
    if not hub.settings.mongo_uri or not hub.settings.mongo_database:
        log.info("Skip dataRecords count; MongoUri empty")
        return
    with Mongo(hub.settings) as mongo:
        n = mongo.count_data_records(submission_id)
        assert n == 0, (
            f"Expected 0 dataRecords documents for submission {submission_id}, got {n}"
        )
        log.info("dataRecords count for %s = %s", submission_id, n)
