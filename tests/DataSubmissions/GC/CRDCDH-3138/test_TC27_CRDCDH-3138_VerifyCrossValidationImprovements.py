"""Katalon: Test Cases/CRDC/DataSubmissions/GC/CRDCDH-3138/TC27_CRDC-VerifyCrossValidationImprovements

`hub` starts signed in as Dcp. Katalon Admin leftover then Dcp is omitted (leftover as Dcp
like TC26). Katalon Admin editPbacPermissions is omitted (EnableAll / existing Dcp perms).
No ValidationReport. Does not download the CV CSV.

Do not Cross Validate DS A. Do not wait for CV table rows on B (empty table). Wait
for B's Cross Validate button to disable then enable again (job done, 5 min).

Flow:
  1. Fail if Submitted or Released submissions already exist for AutomationQA_CV-CRDCDH-3138
  2. DS A: New GC metadata-only, TC27 pack, validate, submit, Release + Confirm Release
  3. DS B: same pack, validate, submit, Cross Validate, wait for the job (button, not rows)
  4. Complete DS A
  5. DS B: Release disabled, Validate, empty CV table, export disabled, then Release enabled
  6. Reject DS B; if A is still Submitted or Released, reject A too (leave Completed A)
"""

from __future__ import annotations

import logging

import pytest
from playwright.sync_api import expect

from crdc_pw.hub import Hub
from crdc_pw.pages.data_submission_details import (
    DS_AUTOMATION_STUDY_CV_3138,
    DataSubmissionDetailPage,
)
from crdc_pw.pages.data_submissions_list import DataSubmissionsListPage
from crdc_pw.utils.ui_helpers import assert_button_enabled, assert_element_text

log = logging.getLogger("crdc_pw.tc3138_27")

TC_PACK = "CRDCDH-3138_TC27"
STUDY_LEFTOVER_TOKEN = "AutomationQA_CV-CRDCDH-3138"
CV_EXPORT_TOOLTIP = "Export all cross validation issues to a CSV file"
CV_EMPTY_COPY = "No cross-validation issues found"
REJECT_COMMENT = "Rejecting this DS to clean up data for future runs (CRDCDH-3138 TC27)"

pytestmark = [pytest.mark.CRDC_DSFlow, pytest.mark.CRDC_Regression]


@pytest.mark.parametrize("hub", ["Dcp"], indirect=True)
def test_TC27_CRDCDH_3138_VerifyCrossValidationImprovements(hub: Hub) -> None:
    ds_list = DataSubmissionsListPage(hub)
    detail = DataSubmissionDetailPage(hub)
    submission_id_a = None
    submission_id_b = None
    try:
        # 1. Leftover Submitted/Released DS on this study would block Release / empty CV
        ds_list.open()
        ds_list.fail_if_submitted_or_released_exist_for_study(STUDY_LEFTOVER_TOKEN)

        # 2. DS A: upload, validate, submit, Release (no Cross Validate)
        name_a = ds_list.create_data_submission(
            "New", "metadata only", "GC", DS_AUTOMATION_STUDY_CV_3138
        )
        log.info("Created submission A: %s", name_a)
        detail.upload_folder(TC_PACK)
        detail.click_validate()
        submission_id_a = detail.submission_id_from_url()
        detail.click_submit_for_review()
        detail.wait_loading_spinner_gone()
        detail.click_release()
        expect(detail.confirm_release_button.first).to_be_enabled(timeout=30_000)
        detail.confirm_release_button.first.click()
        expect(detail.status_label).to_have_text("Released", timeout=30_000)
        log.info("Released submission A: %s (%s)", name_a, submission_id_a)

        # 3. DS B: same pack, validate, submit, Cross Validate (wait for job, not rows)
        ds_list.open()
        name_b = ds_list.create_data_submission(
            "New", "metadata only", "GC", DS_AUTOMATION_STUDY_CV_3138
        )
        log.info("Created submission B: %s", name_b)
        detail.upload_folder(TC_PACK)
        detail.click_validate()
        submission_id_b = detail.submission_id_from_url()
        detail.click_submit_for_review()
        detail.wait_loading_spinner_gone()
        cv = detail.cross_validate_button.first
        expect(cv).to_be_enabled(timeout=30_000)
        cv.click()
        # Katalon clickCrossValidateButton: wait until CrossValidate-Btn is not disabled (5 min).
        # Wait for disabled first so a still-idle enabled button is not treated as finished.
        expect(cv).to_be_disabled(timeout=30_000)
        expect(cv).to_be_enabled(timeout=300_000)
        log.info("Cross-validation finished for submission B: %s (%s)", name_b, submission_id_b)

        # 4. Complete DS A
        detail.open_upload_activity(submission_id_a)
        detail.complete()
        log.info("Completed submission A (%s)", submission_id_a)

        # 5. DS B: Release disabled, empty CV, export disabled, then Release enabled
        detail.open_upload_activity(submission_id_b)
        assert_button_enabled(detail.release_button, False)
        log.info("Assert Release is disabled on submission B after Complete A")
        detail.click_validate()
        detail.open_cross_validation_results()
        expect(detail.cv_table_body.first).to_have_text(CV_EMPTY_COPY, timeout=30_000)
        log.info("Assert Cross Validation table is empty")
        detail.verify_cross_validation_export_controls(enabled=False, tooltip=CV_EXPORT_TOOLTIP)
        assert_button_enabled(detail.release_button, True)
        log.info("Assert Release is enabled on submission B")
    finally:
        # 6. Reject B; reject A only if it still blocks the leftover guard
        if submission_id_b:
            try:
                log.info("Dcp rejecting submission B (%s)", submission_id_b)
                detail.open_upload_activity(submission_id_b)
                detail.reject(REJECT_COMMENT)
                assert_element_text(detail.status_label, "Rejected")
                log.info("Assert submission B status is Rejected")
            except Exception:
                log.exception("TC27 cleanup: could not reject submission %s", submission_id_b)
        if submission_id_a:
            try:
                detail.open_upload_activity(submission_id_a)
                status = " ".join((detail.status_label.inner_text() or "").split())
                if status in ("Submitted", "Released"):
                    log.info(
                        "TC27 cleanup: rejecting submission A (%s) status %s",
                        submission_id_a,
                        status,
                    )
                    detail.reject(REJECT_COMMENT)
                    assert_element_text(detail.status_label, "Rejected")
                    log.info("Assert submission A status is Rejected")
                else:
                    log.info(
                        "TC27 cleanup: leaving submission A (%s) status %s",
                        submission_id_a,
                        status,
                    )
            except Exception:
                log.exception(
                    "TC27 cleanup: could not clean up submission A %s", submission_id_a
                )
