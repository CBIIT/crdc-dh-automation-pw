"""Katalon: Test Cases/CRDC/DataSubmissions/GC/CRDCDH-1228/TC12_CRDC-1228_VerifyMetadataUploadViaCLI

`hub` starts signed in as Submitter.
No ValidationReport (Katalon generateValidationReport omitted in Playwright port).

Needs SubmitterApiToken in config/<profile>.yaml (the test fails with a clear message when it is
empty) and Python 3.13 or newer for the CLI.

Flow:
  1. Submitter creates a New GC metadata-only submission; the page is then on it
  2. Upload the metadata with the CLI (success is the oracle; Katalon has no Upload Activities assert)
"""

from __future__ import annotations

import logging

import pytest

from crdc_pw.hub import Hub
from crdc_pw.pages.cli_uploader import require_submitter_token, upload_files_via_cli
from crdc_pw.pages.data_submission_details import DS_AUTOMATION_STUDY_CREATE
from crdc_pw.pages.data_submissions_list import DataSubmissionsListPage

log = logging.getLogger("crdc_pw.tc1228_12")

TC_NAME = "CRDCDH-1228_TC12"

pytestmark = [pytest.mark.CRDC_DataFileUpload, pytest.mark.CRDC_Regression, pytest.mark.CRDC_Parallel]

@pytest.mark.parametrize("hub", ["Submitter"], indirect=True)
def test_TC12_CRDCDH_1228_VerifyMetadataUploadViaCLI(hub: Hub) -> None:
    require_submitter_token(hub.settings)  # fail before a submission is created
    ds_list = DataSubmissionsListPage(hub)

    # 1. Submitter: create the submission (the browser is now on it; the CLI step reads its id from the URL)
    ds_list.open()
    submission_name = ds_list.create_data_submission(
        "New", "metadata only", "GC", DS_AUTOMATION_STUDY_CREATE
    )
    log.info("Created submission %s", submission_name)

    # 2. CLI upload of the metadata; upload_files_via_cli asserts CLI success
    upload_files_via_cli(hub, TC_NAME, "metadata")
