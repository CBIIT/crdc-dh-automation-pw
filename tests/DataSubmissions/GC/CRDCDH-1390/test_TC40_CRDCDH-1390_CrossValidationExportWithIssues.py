"""Katalon: Test Cases/CRDC/DataSubmissions/GC/CRDCDH-1390/TC40_CRDC-CrossValidationExport_WithIssues

`hub` starts signed in as Submitter; Dcp is reached with switch_user.
No ValidationReport. Does not compare the CV table to the TC25 expected TSV (the Katalon
script body only checks export controls and CSV vs UI row count).

Flow:
  1. Submitter creates two GC metadata-only submissions on autoQA - AutomationQA_CV,
     uploads the TC25 pack into both, validates and submits each
  2. Dcp opens submission 2, Cross Validates, waits for CV table rows
  3. Two export controls, enabled, tooltip copy
  4. Download filename prefix is the submission name; CSV data rows match the UI table
     (every page, 50 rows per page — Katalon readCrossValidationResultsTableFromUI)
  5. Dcp rejects submission 2, then submission 1 (finally, even if an assert failed)
"""

from __future__ import annotations

import logging

import pytest
from playwright.sync_api import expect

from crdc_pw.auth import switch_user
from crdc_pw.hub import Hub
from crdc_pw.pages.data_submission_details import DS_AUTOMATION_STUDY_CV, DataSubmissionDetailPage
from crdc_pw.pages.data_submissions_list import DataSubmissionsListPage
from crdc_pw.utils.ui_helpers import assert_element_text

log = logging.getLogger("crdc_pw.tc1390_40")

TC_PACK = "CRDCDH-1051_TC25"
CV_EXPORT_TOOLTIP = "Export all cross validation issues to a CSV file"

pytestmark = [pytest.mark.CRDC_DSFlow, pytest.mark.CRDC_Regression]


@pytest.mark.parametrize("hub", ["Submitter"], indirect=True)
def test_TC40_CRDCDH_1390_CrossValidationExportWithIssues(hub: Hub) -> None:
    ds_list = DataSubmissionsListPage(hub)
    detail = DataSubmissionDetailPage(hub)
    submission_id_1 = None
    submission_id_2 = None
    try:
        # 1a. Submitter: submission 1
        ds_list.open()
        name_1 = ds_list.create_data_submission("New", "metadata only", "GC", DS_AUTOMATION_STUDY_CV)
        log.info("Created submission 1: %s", name_1)
        detail.upload_folder(TC_PACK)
        detail.click_validate()
        detail.click_submit_for_review()
        detail.wait_loading_spinner_gone()
        submission_id_1 = detail.submission_id_from_url()
        log.info("Submitter submitted submission 1: %s (%s)", name_1, submission_id_1)

        # 1b. Submitter: submission 2 (same pack)
        ds_list.open()
        name_2 = ds_list.create_data_submission("New", "metadata only", "GC", DS_AUTOMATION_STUDY_CV)
        log.info("Created submission 2: %s", name_2)
        detail.upload_folder(TC_PACK)
        detail.click_validate()
        detail.click_submit_for_review()
        detail.wait_loading_spinner_gone()
        submission_id_2 = detail.submission_id_from_url()
        log.info("Submitter submitted submission 2: %s (%s)", name_2, submission_id_2)

        # 2. Dcp: Cross Validate submission 2 until CV rows appear
        switch_user(hub, "Dcp")
        detail.open_upload_activity(submission_id_2)
        log.info("Dcp opened submission 2 (%s); clicking Cross Validate", submission_id_2)
        expect(detail.cross_validate_button.first).to_be_enabled(timeout=30_000)
        detail.cross_validate_button.first.click()
        detail.wait_for_cross_validation_table_rows()
        log.info("Cross Validation table has rows for submission 2")

        # 3. Export controls: two buttons, enabled, tooltip
        detail.verify_cross_validation_export_controls(enabled=True, tooltip=CV_EXPORT_TOOLTIP)

        # 4. Download: filename prefix and CSV data rows vs UI table (all pages)
        submission_name = detail.read_summary_header()["submission_name"]
        detail.export_cross_validation_csv_and_verify(submission_name)
        log.info("Assert Cross Validation CSV export for %s", submission_name)
    finally:
        # 5. Reject both so leftovers do not block TC26 (DS2 first, then DS1)
        ids = [sid for sid in (submission_id_2, submission_id_1) if sid]
        if ids:
            if hub.role != "Dcp":
                switch_user(hub, "Dcp")
            for sid in ids:
                try:
                    log.info("Dcp rejecting submission %s", sid)
                    detail.open_upload_activity(sid)
                    detail.reject("testing Reject")
                    assert_element_text(detail.status_label, "Rejected")
                    log.info("Assert submission %s status is Rejected", sid)
                except Exception:
                    log.exception("TC40 cleanup: could not reject submission %s", sid)
