"""Katalon: Test Cases/CRDC/AuxiliaryTests/TC02_DeleteNodeFromDataView

`hub` is already signed in as Submitter (fixture). This file is the scenario after login.

Flow:
  1. Create a New GC metadata-only submission on ATS - AutoTest-Study
  2. Upload a unique program.tsv (program_acronym timestamped)
  3. Data View (already on program): select all rows, Delete, confirm
  4. Wait for the deletion alert to appear and then go away (up to 120s)
  5. PW-only: the program node has 0 rows, or it is gone from Node Type

Katalon asserts nothing after the delete (the alert wait also passes if it never appeared).
Needs the ATS study on the profile (same as CRDCDH-514 TC06).
"""

from __future__ import annotations

import logging

import pytest

from crdc_pw.hub import Hub
from crdc_pw.pages.data_submission_details import DataSubmissionDetailPage
from crdc_pw.pages.data_submissions_list import DataSubmissionsListPage
from crdc_pw.utils.pbac_helpers import AUTOMATION_STUDY_DS, prepare_unique_program_tsv

log = logging.getLogger("crdc_pw.tc02_delete_node")

pytestmark = [pytest.mark.CRDC_Auxiliary, pytest.mark.CRDC_Parallel]

@pytest.mark.parametrize("hub", ["Submitter"], indirect=True)
def test_TC02_DeleteNodeFromDataView(hub: Hub) -> None:
    ds_list = DataSubmissionsListPage(hub)
    detail = DataSubmissionDetailPage(hub)

    ds_list.open()
    submission_name = ds_list.create_data_submission(
        "New", "metadata only", "GC", AUTOMATION_STUDY_DS
    )
    log.info("Created submission %s", submission_name)
    detail.wait_loading_spinner_gone()

    temp = prepare_unique_program_tsv()
    try:
        detail.upload_metadata_file(temp)
    finally:
        temp.unlink(missing_ok=True)

    detail.open_data_view()
    detail.select_all_data_view_rows()
    detail.delete_selected_and_confirm()
    detail.wait_deletion_done(timeout_s=120)
    detail.verify_data_view_empty("program")
    log.info("PASS TC02: deleted program node from Data View (%s)", submission_name)
