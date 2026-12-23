"""Katalon: Test Cases/CRDC/DataSubmissions/GC/CRDCDH-1163/TC17_CRDC-1163-DCPValidationAfterSubmissionSubmittedDataFiles

`hub` starts signed in as Submitter; Dcp is reached with switch_user.
No ValidationReport (Katalon generateValidationReport omitted in Playwright port).

Needs SubmitterApiToken in config/<profile>.yaml (the test fails with a clear message when it is
empty) and Python 3.13 or newer for the CLI.

Flow:
  1. Submitter creates a New GC both (metadata and data files) submission on ATS
  2. Upload a unique program.tsv, parent nodes matching the CLI manifest, then CLI-upload the TC17 data files
  3. Reload, select Validation Type Both (wait until Upload Activities is not Uploading),
     Validation Target All, validate and submit
  4. Dcp opens that submission by id: status is Submitted, Validate is still enabled,
     Validation Type is Both, Validation Target is All Uploaded Data, and
     New Uploaded Data is not selected
"""

from __future__ import annotations

import logging

import pytest

from crdc_pw.auth import switch_user
from crdc_pw.hub import Hub
from crdc_pw.pages.cli_uploader import require_submitter_token, upload_files_via_cli
from crdc_pw.pages.data_submission_details import DataSubmissionDetailPage
from crdc_pw.pages.data_submissions_list import DataSubmissionsListPage
from crdc_pw.utils.pbac_helpers import AUTOMATION_STUDY_DS, prepare_unique_program_tsv
from crdc_pw.utils.ui_helpers import (
    assert_button_enabled,
    assert_button_selected,
    assert_element_text,
)

log = logging.getLogger("crdc_pw.tc1163_17")

TC_NAME = "CRDCDH-1163_TC17"

pytestmark = [pytest.mark.CRDC_DSFlow, pytest.mark.CRDC_Regression]


@pytest.mark.parametrize("hub", ["Submitter"], indirect=True)
def test_TC17_CRDCDH_1163_DCPValidationAfterSubmissionSubmittedDataFiles(hub: Hub) -> None:
    require_submitter_token(hub.settings)  # fail before a submission is created
    ds_list = DataSubmissionsListPage(hub)
    detail = DataSubmissionDetailPage(hub)

    # 1. Submitter: New GC both on ATS
    ds_list.open()
    submission_name = ds_list.create_data_submission(
        "New", "both", "GC", AUTOMATION_STUDY_DS
    )
    log.info("Created submission %s", submission_name)
    detail.wait_loading_spinner_gone()

    # 2. Unique program.tsv, parent nodes matching the CLI manifest, then CLI data files
    temp = prepare_unique_program_tsv()
    try:
        detail.upload_metadata_file(temp)
    finally:
        temp.unlink(missing_ok=True)
    detail.upload_folder(TC_NAME)
    upload_files_via_cli(hub, TC_NAME, "datafile")

    # 3. Reload, Both + All, validate, submit
    hub.page.reload(wait_until="load")
    detail.wait_loading_spinner_gone()
    detail.select_validation_type_both()
    detail.validation_target_all_radio.first.click()
    detail.click_validate()
    detail.click_submit_for_review()
    detail.wait_loading_spinner_gone()
    submission_id = detail.submission_id_from_url()

    # 4. Dcp: open the submission by id
    switch_user(hub, "Dcp")
    detail.open_upload_activity(submission_id)

    assert_element_text(detail.status_label, "Submitted")
    log.info("Assert status is Submitted")
    assert_button_enabled(detail.validate_button, True)
    assert_button_selected(detail.validation_type_both_radio, True)
    assert_button_selected(detail.validation_target_all_radio, True)
    assert_button_selected(detail.validation_target_new_radio, False)
    log.info("Assert Dcp validation controls for a Submitted metadata-and-data-files submission")
