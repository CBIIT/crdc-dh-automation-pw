"""Katalon: Test Cases/CRDC/DataSubmissions/GC/CRDCDH-2765-Partial/TC28_VerifyUnicodeDataFileUploadViaCLI

`hub` starts signed in as Submitter.
No ValidationReport (Katalon generateValidationReport omitted in Playwright port).

Needs SubmitterApiToken in config/<profile>.yaml (the test fails with a clear message when it is
empty) and Python 3.13 or newer for the CLI.

Flow:
  1. Submitter creates a New GC "both" (metadata and data files) submission; the page is then on it
  2. Upload unicode-named data files (including zip archives) with the CLI
  3. Reload, wait until Upload Activities has no Uploading row
  4. Upload Activities: Metadata batch of 4 Uploaded, Data File batch of 11 Uploaded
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

log = logging.getLogger("crdc_pw.tc2765_28")

TC_NAME = "CRDCDH-2765_TC28"

pytestmark = [pytest.mark.CRDC_DataFileUpload, pytest.mark.CRDC_Regression, pytest.mark.CRDC_Parallel]

@pytest.mark.parametrize("hub", ["Submitter"], indirect=True)
def test_TC28_CRDCDH_2765_VerifyUnicodeDataFileUploadViaCLI(hub: Hub) -> None:
    require_submitter_token(hub.settings)  # fail before a submission is created
    ds_list = DataSubmissionsListPage(hub)
    detail = DataSubmissionDetailPage(hub)

    # 1. Submitter: create the submission (the browser is now on it; the CLI step reads its id from the URL)
    ds_list.open()
    submission_name = ds_list.create_data_submission("New", "both", "GC", DS_AUTOMATION_STUDY_CREATE)
    log.info("Created submission %s", submission_name)

    # 2. CLI upload of unicode-named data files including zip archives
    upload_files_via_cli(hub, TC_NAME, "datafile")

    # 3. Reload so Upload Activities shows the CLI batches, then wait until none are Uploading
    hub.page.reload(wait_until="load")
    detail.wait_for_upload_activities_no_uploading()

    # 4. Upload Activities: Metadata 4 Uploaded, Data File 11 Uploaded
    detail.verify_upload_activities_batch_row("Metadata", 4, "Uploaded")
    detail.verify_upload_activities_batch_row("Data File", 11, "Uploaded")
