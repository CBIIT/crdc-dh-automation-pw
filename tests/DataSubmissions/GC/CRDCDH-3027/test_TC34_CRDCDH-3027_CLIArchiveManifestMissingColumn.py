"""Katalon: Test Cases/CRDC/DataSubmissions/GC/CRDCDH-3027-Partial/TC34_CRDC-3027-CLIArchiveManifestMissingColumn

`hub` starts signed in as Submitter.
No ValidationReport (Katalon generateValidationReport omitted in Playwright port).

Needs SubmitterApiToken in config/<profile>.yaml (the test fails with a clear message when it is
empty) and Python 3.13 or newer for the CLI.

Flow:
  1. Submitter creates a New GC "both" submission; the page is then on it
  2. Upload the zip with the CLI. The archive manifest is missing a required column, so the CLI
     cannot validate the zip
  3. The CLI's upload report has, for each file, the errors in CRDCDH-3027_TC34/expected/*.tsv

Differences from Katalon: it only logged a warning when the CLI output lacked the success lines, and it
did not say so; here the upload is told to expect validation errors, and step 3 is the check.
"""

from __future__ import annotations

import logging

import pytest

from crdc_pw.hub import Hub
from crdc_pw.pages.data_submission_details import DS_AUTOMATION_STUDY_CREATE
from crdc_pw.pages.data_submissions_list import DataSubmissionsListPage
from crdc_pw.utils.cli_verifications import verify_cli_error_messages
from crdc_pw.pages.cli_uploader import require_submitter_token, upload_files_via_cli

log = logging.getLogger("crdc_pw.tc3027_34")

TC_NAME = "CRDCDH-3027_TC34"

pytestmark = [pytest.mark.CRDC_DataFileUpload, pytest.mark.CRDC_Regression, pytest.mark.CRDC_Parallel]

@pytest.mark.parametrize("hub", ["Submitter"], indirect=True)
def test_TC34_CRDCDH_3027_CLIArchiveManifestMissingColumn(hub: Hub) -> None:
    require_submitter_token(hub.settings)  # fail before a submission is created
    ds_list = DataSubmissionsListPage(hub)

    # 1. Submitter: create the submission (the browser is now on it; the CLI step reads its id from the URL)
    ds_list.open()
    submission_name = ds_list.create_data_submission("New", "both", "GC", DS_AUTOMATION_STUDY_CREATE)
    log.info("Created submission %s", submission_name)

    # 2. CLI upload of the zip; the CLI is expected to reject the missing archive-manifest column
    upload = upload_files_via_cli(hub, TC_NAME, "datafile", expect_validation_errors=True)

    # 3. Upload report errors per file vs expected
    verify_cli_error_messages(upload, TC_NAME)
