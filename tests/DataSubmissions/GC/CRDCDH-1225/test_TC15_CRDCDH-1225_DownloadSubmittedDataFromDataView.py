"""Katalon: CRDCDH-1225/TC15_CRDC-1225-DownloadSubmittedDataFromDataView.

Flow:
  1. Create an empty metadata-only submission as Submitter.
  2. Check Data View pagination, export buttons and tooltip label.
  3. Check Validation Results export buttons and hover text without downloading.
"""

from __future__ import annotations

import pytest
from playwright.sync_api import expect

from crdc_pw.hub import Hub
from crdc_pw.pages.data_submission_details import DataSubmissionDetailPage
from crdc_pw.pages.data_submissions_list import DataSubmissionsListPage
from crdc_pw.utils.pbac_helpers import AUTOMATION_STUDY_DS
from crdc_pw.utils.ui_helpers import verify_tooltip_on_hover_page

pytestmark = [pytest.mark.CRDC_DSFlow, pytest.mark.CRDC_Regression, pytest.mark.CRDC_Parallel]


@pytest.mark.parametrize("hub", ["Submitter"], indirect=True)
def test_TC15_CRDCDH_1225_DownloadSubmittedDataFromDataView(hub: Hub) -> None:
    ds_list = DataSubmissionsListPage(hub)
    detail = DataSubmissionDetailPage(hub)

    # 1. Create a New GC submission on ATS and leave it empty.
    ds_list.open()
    ds_list.create_data_submission("New", "metadata only", "GC", AUTOMATION_STUDY_DS)

    # 2. Data View exposes the export tooltip through its aria-label.
    detail.open_data_view()
    expect(detail.data_view_pagination.first).to_be_visible()
    expect(detail.data_view_export_buttons).to_have_count(2)
    expect(detail.data_view_export_tooltip).to_have_attribute(
        "aria-label", "Export submitted metadata for selected node type"
    )

    # 3. Check the default Validation Results view before any validation has run.
    detail.open_validation_results_tab()
    expect(detail.validation_results_export_buttons).to_have_count(2)
    verify_tooltip_on_hover_page(
        detail, detail.validation_results_export_tooltip, "Export filtered validation issues to Excel"
    )
