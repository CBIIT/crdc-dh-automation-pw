"""Katalon: Test Cases/CRDC/DataSubmissions/GC/CRDCDH-1405/TC107_CRDC-1405-UploadActivitiesBatchErrorsGC

`hub` is already signed in as Submitter (fixture). This file is the scenario after login.
No ValidationReport (Katalon generateValidationReport omitted in Playwright port).

Flow:
  1. Create a New GC metadata-only submission for the autoQA study (opens its Upload Activities page)
  2. Upload the invalid metadata TSV in InputFiles/CRDC/MetadataData/CRDCDH-1405_TC107
  3. Upload Activities shows a Metadata batch of 1 file with status Failed
  4. The Upload Errors modal shows exactly the errors in CRDCDH-1405_TC107/expected/*.tsv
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

log = logging.getLogger("crdc_pw.tc1405_107")

TC_NAME = "CRDCDH-1405_TC107"

pytestmark = [pytest.mark.CRDC_DataFileUpload, pytest.mark.CRDC_Regression, pytest.mark.CRDC_Parallel]

@pytest.mark.parametrize("hub", ["Submitter"], indirect=True)
def test_TC107_CRDCDH_1405_UploadActivitiesBatchErrorsGC(hub: Hub) -> None:
    ds_list = DataSubmissionsListPage(hub)
    detail = DataSubmissionDetailPage(hub)

    # 1. Create a New GC metadata-only data submission
    ds_list.open()
    submission_name = ds_list.create_data_submission(
        "New", "metadata only", "GC", DS_AUTOMATION_STUDY_CREATE
    )
    log.info("Created submission %s", submission_name)

    # 2. Upload the invalid metadata folder
    detail.upload_folder(TC_NAME)

    # 3. Upload Activities: Metadata batch, 1 file, Failed
    detail.verify_upload_activities_batch_row("Metadata", 1, "Failed")
    log.info("Assert Upload Activities: Metadata batch, 1 file, Failed")

    # 4. Upload Errors modal vs expected TSVs
    detail.verify_upload_errors_modal(TC_NAME)
    log.info("Assert Upload Errors modal matches expected errors for %s", TC_NAME)
