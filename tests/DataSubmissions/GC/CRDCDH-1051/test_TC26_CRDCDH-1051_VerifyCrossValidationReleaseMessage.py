"""Katalon: Test Cases/CRDC/DataSubmissions/GC/CRDCDH-1051/TC26_CRDC-VerifyCrossValidationReleaseMessage

`hub` starts signed in as Dcp. Katalon Admin editPbacPermissions('Dcp', 'positive') is omitted
(EnableAll / existing Dcp perms). No ValidationReport.

Flow:
  1. Fail if Submitted or Released submissions already exist for AutomationQA_CV
  2. Dcp creates DS1 (New GC metadata-only on autoQA - AutomationQA_CV), uploads the
     TC26 program.tsv, leaves it In Progress
  3. Dcp creates DS2 with the same pack, validates and submits
  4. Release dialog: Confirm Release and Cancel are visible; copy is the ongoing-study
     message. Cancel dismisses the dialog (do not Confirm Release)
  5. Reject DS2 so the next run can start
"""

from __future__ import annotations

import logging

import pytest
from playwright.sync_api import expect

from crdc_pw.hub import Hub
from crdc_pw.pages.data_submission_details import DS_AUTOMATION_STUDY_CV, DataSubmissionDetailPage
from crdc_pw.pages.data_submissions_list import DataSubmissionsListPage
from crdc_pw.utils.ui_helpers import assert_element_text

log = logging.getLogger("crdc_pw.tc1051_26")

TC_NAME = "CRDCDH-1051_TC26"
STUDY_LEFTOVER_TOKEN = "AutomationQA_CV"
ONGOING_RELEASE_COPY = (
    "There are other data submissions for the same study currently ongoing. "
    "Are you sure you want to release this data submission to Data Commons?"
)

pytestmark = [pytest.mark.CRDC_DSFlow, pytest.mark.CRDC_Regression]


@pytest.mark.parametrize("hub", ["Dcp"], indirect=True)
def test_TC26_CRDCDH_1051_VerifyCrossValidationReleaseMessage(hub: Hub) -> None:
    ds_list = DataSubmissionsListPage(hub)
    detail = DataSubmissionDetailPage(hub)

    # 1. Leftover Submitted/Released DS on this study would change the Release dialog
    ds_list.open()
    ds_list.fail_if_submitted_or_released_exist_for_study(STUDY_LEFTOVER_TOKEN)

    # 2. DS1: same program pack, leave In Progress
    name_1 = ds_list.create_data_submission("New", "metadata only", "GC", DS_AUTOMATION_STUDY_CV)
    log.info("Created submission 1 (In Progress): %s", name_1)
    detail.upload_folder(TC_NAME)

    # 3. DS2: same pack, validate and submit
    ds_list.open()
    name_2 = ds_list.create_data_submission("New", "metadata only", "GC", DS_AUTOMATION_STUDY_CV)
    log.info("Created submission 2: %s", name_2)
    submission_id_2 = None
    try:
        detail.upload_folder(TC_NAME)
        detail.click_validate()
        detail.click_submit_for_review()
        detail.wait_loading_spinner_gone()
        submission_id_2 = detail.submission_id_from_url()
        log.info("Submitted submission 2: %s (%s)", name_2, submission_id_2)

        # 4. Release dialog for an ongoing study (do not confirm)
        detail.click_release()
        expect(detail.confirm_release_button.first).to_be_visible()
        expect(detail.cancel_button.first).to_be_visible()
        assert_element_text(detail.release_confirmation_text, ONGOING_RELEASE_COPY)
        log.info("Assert ongoing-study Release dialog copy")
        detail.cancel_button.first.click()
        expect(detail.confirm_release_button.first).to_be_hidden()
    finally:
        # 5. Reject DS2 so the next run is not blocked (even if a dialog assert failed)
        if submission_id_2:
            try:
                confirm = detail.confirm_release_button.first
                if confirm.is_visible():
                    detail.cancel_button.first.click()
                    expect(confirm).to_be_hidden()
                log.info("Dcp rejecting submission 2 (%s)", submission_id_2)
                detail.reject("Rejecting this DS to clean up data for future runs")
                assert_element_text(detail.status_label, "Rejected")
                log.info("Assert submission 2 status is Rejected")
            except Exception:
                log.exception("TC26 cleanup: could not reject submission %s", submission_id_2)
