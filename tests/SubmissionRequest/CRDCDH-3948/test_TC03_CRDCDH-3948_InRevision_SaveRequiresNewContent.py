"""Katalon: Test Cases/CRDC/SubmissionRequest/CRDCDH-3948/TC03_CRDCDH-3948_InRevision_SaveRequiresNewContent

CRDCDH-3948 TC03 — Submission Request status: In Revision (after Fed Lead return-to-user).
Submitter submit → Fed Lead Cancel then Confirm Return request to user (CRDCDH-4007) →
Fed Lead INQUIRED → Submitter reopens form; Full History In Revision tooltip; Download PDF;
Save rules; save keeps IN REVISION. May fail on Hub envs without FE CRDCDH-4010
(old inquire comment dialog).
Fixture starts signed in as Submitter; page objects are Hub-backed (survive switch_user).

Flow:
  1. Submitter fills all sections and submits
  2. Fed Lead opens Return request to user, Cancel (IN REVIEW), then Confirm
  3. Fed Lead reopens View — INQUIRED
  4. Submitter reopens form — IN REVISION
  5. Full History tooltips and Download PDF, then Section A
  6. Save disabled until PI Address edit; save keeps IN REVISION
"""

from __future__ import annotations

import logging

import pytest

from crdc_pw.auth import switch_user
from crdc_pw.hub import Hub
from crdc_pw.pages.submission_request_form import (
    SR_IMPORT_NO_CHANGES_MESSAGE,
    SR_STATUS_DESCRIPTIONS,
    SubmissionRequestFormPage,
)
from crdc_pw.pages.submission_requests_list import SubmissionRequestsListPage

log = logging.getLogger("crdc_pw.tc_crdcdh_3948")

pytestmark = [
    pytest.mark.CRDC_SubmissionRequests,
    pytest.mark.CRDC_Regression,
    pytest.mark.CRDC_Parallel,
]


@pytest.mark.parametrize("hub", ["Submitter"], indirect=True)
def test_TC03_CRDCDH_3948_InRevision_SaveRequiresNewContent(hub: Hub) -> None:
    sr_list = SubmissionRequestsListPage(hub)
    form = SubmissionRequestFormPage(hub)

    # --- Submitter: full questionnaire and submit ---
    sr_list.open()
    sr_list.start_new_submission_request()
    form.fill_submission_request_all_sections(
        2,
        "Other",
        6,
        1,
        1,
        "Open",
        "Yes",
        "Cholangiocarcinoma",
        "Homo",
        1,
        "genomics",
        "proteomics",
        5,
        6,
        1,
        1,
    )
    study_name = SubmissionRequestFormPage.last_entered_study_title
    assert study_name
    form.click_submit_button()

    # Step 1: Fed Lead opens Return request to user, Cancel (status stays In Review), then Confirm.
    switch_user(hub, "Fedlead")
    form.open_return_request_to_user_dialog(study_name)
    form.cancel_return_request_to_user_dialog()
    form.assert_status("IN REVIEW")
    form.inquire_submission_request(study_name)
    # Confirm sends Fed Lead to the list; reopen View to read the form status bar.
    form.open_submission_request_form_for_study(study_name)
    form.assert_status("INQUIRED")

    # Step 2: Submitter reopens form from list — verify status bar IN REVISION.
    switch_user(hub, "Submitter")
    form.open_submission_request_form_for_study(study_name)
    form.assert_status("IN REVISION")

    # Step 2b: Full History In Revision tooltip (CRDCDH-563) and Download PDF.
    form.open_full_history_dialog()
    form.assert_full_history_contains_status("In Revision")
    form.verify_full_history_status_tooltips(SR_STATUS_DESCRIPTIONS)
    form.close_full_history_dialog()
    form.download_submission_request_pdf()
    # PDF lives on Review (no Save). Return to Section A for the Save-disabled checks.
    form.click_progress_bar_section_a()

    # Step 3: No new edits — Save disabled and tooltip.
    form.assert_save_disabled()
    form.assert_save_disabled_tooltip()

    # Step 4: Export and re-import unchanged Excel — no-change snackbar (3948 req 3); Save still disabled.
    exported = form.export_form_excel()
    form.import_form_excel(exported)
    form.assert_snackbar_contains(SR_IMPORT_NO_CHANGES_MESSAGE)
    form.assert_save_disabled()

    # Step 5: Edit PI Address — verify Save enabled.
    form.set_pi_address("3 Automation Test Address")
    form.assert_save_enabled()

    # Step 6: Save while In Revision — status remains IN REVISION (does not revert to In Progress).
    form.click_save()
    form.assert_status("IN REVISION")

    log.info("PASS CRDCDH-3948 TC03 as %s", hub.role)
