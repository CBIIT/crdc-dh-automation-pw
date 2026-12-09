"""Katalon: Test Cases/CRDC/DataSubmissions/GC/CRDCDH-1394/TC24_CRDC-VerifyCrossValidationRelease

`hub` starts signed in as Dcp. Katalon Admin editPbacPermissions('Dcp', 'positive') is omitted
(EnableAll / existing Dcp perms). No ValidationReport.

Flow:
  1. Dcp creates a New GC metadata-only submission on ATS - AutoTest-Study
  2. Uploads a unique program.tsv, validates and submits
  3. Release is disabled
  4. Cross Validate (wait until the button is enabled again)
  5. Release is enabled
"""

from __future__ import annotations

import logging

import pytest
from playwright.sync_api import expect

from crdc_pw.hub import Hub
from crdc_pw.pages.data_submission_details import DataSubmissionDetailPage
from crdc_pw.pages.data_submissions_list import DataSubmissionsListPage
from crdc_pw.utils.pbac_helpers import AUTOMATION_STUDY_DS, prepare_unique_program_tsv
from crdc_pw.utils.ui_helpers import assert_button_enabled

log = logging.getLogger("crdc_pw.tc1394_24")

pytestmark = [pytest.mark.CRDC_DSFlow, pytest.mark.CRDC_Regression]


@pytest.mark.parametrize("hub", ["Dcp"], indirect=True)
def test_TC24_CRDCDH_1394_VerifyCrossValidationRelease(hub: Hub) -> None:
    ds_list = DataSubmissionsListPage(hub)
    detail = DataSubmissionDetailPage(hub)

    # 1. Dcp: create metadata-only submission on ATS
    ds_list.open()
    submission_name = ds_list.create_data_submission(
        "New", "metadata only", "GC", AUTOMATION_STUDY_DS
    )
    log.info("Created submission %s", submission_name)
    detail.wait_loading_spinner_gone()

    # 2. Unique program.tsv, validate, submit
    temp = prepare_unique_program_tsv()
    try:
        detail.upload_metadata_file(temp)
    finally:
        temp.unlink(missing_ok=True)
    detail.click_validate()
    detail.click_submit_for_review()
    detail.wait_loading_spinner_gone()

    # 3. Release is disabled until Cross Validate
    expect(detail.release_button.first).to_be_visible(timeout=30_000)
    assert_button_enabled(detail.release_button, False)
    log.info("Assert Release is disabled after submit")

    # 4. Cross Validate (Katalon waits until the control is enabled again)
    expect(detail.cross_validate_button.first).to_be_enabled(timeout=30_000)
    detail.cross_validate_button.first.click()
    expect(detail.cross_validate_button.first).to_be_enabled(timeout=300_000)
    log.info("Cross-validation finished")

    # 5. Release is enabled
    assert_button_enabled(detail.release_button, True)
    log.info("Assert Release is enabled after Cross Validate")
