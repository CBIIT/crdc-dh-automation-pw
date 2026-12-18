"""Katalon: CRDCDH-1804/TC14_CRDC-VerifyDataViewDeleteRecordsTooltips.

Flow:
  1. Create a New GC submission for metadata and data files as Submitter.
  2. Upload participant metadata and check the records tooltip.
  3. Upload the TC18 files via CLI and refresh Upload Activities.
  4. Check the data file tooltip without deleting anything.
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
from crdc_pw.utils.ui_helpers import verify_tooltip_on_hover_page
from crdc_pw.utils.validation_results import metadata_dir

pytestmark = [pytest.mark.CRDC_DSFlow, pytest.mark.CRDC_Regression]


@pytest.mark.parametrize("hub", ["Submitter"], indirect=True)
def test_TC14_CRDCDH_1804_VerifyDataViewDeleteRecordsTooltips(hub: Hub) -> None:
    require_submitter_token(hub.settings)
    ds_list = DataSubmissionsListPage(hub)
    detail = DataSubmissionDetailPage(hub)

    # 1. Capture the new submission ID to return to Upload Activities from Data View.
    ds_list.open()
    ds_list.create_data_submission("New", "both", "GC", DS_AUTOMATION_STUDY_CREATE)
    submission_id = detail.submission_id_from_url()

    # 2. Check the Delete tooltip for the uploaded metadata records.
    detail.upload_metadata_file(metadata_dir("PBAC") / "participant.tsv")
    detail.open_data_view()
    detail.select_data_view_node("participant")
    verify_tooltip_on_hover_page(
        detail, detail.data_view_delete_tooltip, "Delete all the selected records from this data submission"
    )

    # 3. Reload directly on Upload Activities so the wait reads batches, not participant rows.
    upload_files_via_cli(hub, "CRDCDH-699_TC18", "datafile")
    detail.open_upload_activity(submission_id)
    detail.wait_for_upload_activities_no_uploading()

    # 4. The same control now describes deletion of data files.
    detail.open_data_view()
    detail.select_data_view_node("data file")
    verify_tooltip_on_hover_page(
        detail, detail.data_view_delete_tooltip, "Delete all the selected data files from this data submission"
    )
