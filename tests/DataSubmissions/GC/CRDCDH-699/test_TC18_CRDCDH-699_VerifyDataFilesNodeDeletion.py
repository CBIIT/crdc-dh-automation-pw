"""Katalon: CRDCDH-699/TC18_CRDC-699-VerifyDataFilesNodeDeletion.

Flow:
  1. Create a New GC submission for metadata and data files as Submitter.
  2. Upload the TC18 data files via CLI and wait for Upload Activities.
  3. Select all rows on the data file node and confirm deletion.
  4. Wait for completion and verify the node is empty or gone (Playwright-only check).
"""

from __future__ import annotations

import pytest

from crdc_pw.hub import Hub
from crdc_pw.pages.cli_uploader import require_submitter_token, upload_files_via_cli
from crdc_pw.pages.data_submission_details import (
    DS_AUTOMATION_STUDY_CREATE,
    DataSubmissionDetailPage,
)
from crdc_pw.pages.data_submissions_list import DataSubmissionsListPage

pytestmark = [pytest.mark.CRDC_DSFlow, pytest.mark.CRDC_Regression]


@pytest.mark.parametrize("hub", ["Submitter"], indirect=True)
def test_TC18_CRDCDH_699_VerifyDataFilesNodeDeletion(hub: Hub) -> None:
    require_submitter_token(hub.settings)
    ds_list = DataSubmissionsListPage(hub)
    detail = DataSubmissionDetailPage(hub)

    # 1. Create a separate submission so deletion affects only this case.
    ds_list.open()
    ds_list.create_data_submission("New", "both", "GC", DS_AUTOMATION_STUDY_CREATE)

    # 2. Refresh Upload Activities after the CLI finishes.
    upload_files_via_cli(hub, "CRDCDH-699_TC18", "datafile")
    hub.page.reload(wait_until="load")
    detail.wait_for_upload_activities_no_uploading()

    # 3. Require a nonempty data file node before selecting and deleting its rows.
    detail.open_data_view()
    detail.select_data_view_node("data file")
    assert detail.read_visible_row_count() > 0, "No uploaded data files to delete"
    detail.select_all_data_view_rows()
    detail.delete_selected_and_confirm()

    # 4. Katalon stops after the alert clears; also check the result as in Auxiliary TC02.
    detail.wait_deletion_done(timeout_s=120)
    detail.verify_data_view_empty("data file")
