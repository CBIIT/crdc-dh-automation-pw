"""Katalon: Test Cases/CRDC/AuxiliaryTests/TC05_DeleteRowsFromDataView

`hub` is already signed in as Submitter (fixture). This file is the scenario after login.

Flow:
  1. Create a New GC metadata-only submission on ATS - AutoTest-Study
  2. Upload PBAC/participant.tsv
  3. Data View (already on participant): record pagination total, rows per page 50, tick 37 rows
  4. Delete, confirm, wait for the deletion alert to appear and then go away (up to 60s)
  5. PW-only: pagination total is the recorded total minus 37

Katalon asserts nothing after the delete (the alert wait also passes if it never appeared).
Needs the ATS study on the profile (same as CRDCDH-514 TC06).
"""

from __future__ import annotations

import logging

import pytest

from crdc_pw.hub import Hub
from crdc_pw.locators.loader import repo_root
from crdc_pw.pages.data_submission_details import DataSubmissionDetailPage
from crdc_pw.pages.data_submissions_list import DataSubmissionsListPage
from crdc_pw.utils.pbac_helpers import AUTOMATION_STUDY_DS

log = logging.getLogger("crdc_pw.tc05_delete_rows")

pytestmark = [pytest.mark.CRDC_Auxiliary, pytest.mark.CRDC_Parallel]

PARTICIPANT_TSV = repo_root() / "InputFiles/CRDC/MetadataData/PBAC/participant.tsv"
ROWS_TO_DELETE = 37


@pytest.mark.parametrize("hub", ["Submitter"], indirect=True)
def test_TC05_DeleteRowsFromDataView(hub: Hub) -> None:
    ds_list = DataSubmissionsListPage(hub)
    detail = DataSubmissionDetailPage(hub)

    ds_list.open()
    submission_name = ds_list.create_data_submission(
        "New", "metadata only", "GC", AUTOMATION_STUDY_DS
    )
    log.info("Created submission %s", submission_name)
    detail.wait_loading_spinner_gone()

    detail.upload_metadata_file(PARTICIPANT_TSV)

    detail.open_data_view()
    before = detail.data_view_total()
    assert before > ROWS_TO_DELETE, (
        f"expected more than {ROWS_TO_DELETE} participant rows before delete; Data View total={before}"
    )
    detail.change_rows_per_page(50)
    detail.select_first_data_view_rows(ROWS_TO_DELETE)
    detail.delete_selected_and_confirm()
    detail.wait_deletion_done(timeout_s=60)
    detail.verify_data_view_total(before - ROWS_TO_DELETE)
    log.info(
        "PASS TC05: deleted %s participant rows from Data View (%s; %s -> %s)",
        ROWS_TO_DELETE,
        submission_name,
        before,
        before - ROWS_TO_DELETE,
    )
