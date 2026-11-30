"""Katalon: Test Cases/CRDC/AuxiliaryTests/CRDCDH-3913/TC01_CRDCDH-3913_ManageStudiesCsvExport

`hub` is already signed in as Admin (fixture). This file is the scenario after login.

Flow:
  1. Admin opens Manage Studies; Export is enabled with the "Export the current list" tooltip
  2. A study filter that matches nothing: total 0, Export disabled, "No results to export" tooltip
  3. Reset, then autoQA / AutoTest-Program / Active / Open: total is above 0
  4. If the total is above 10, show 10 rows per page, so the CSV must hold more than the visible page
  5. Export: file name, header columns, data rows equal the UI total, Name or Acronym has autoQA
  6. Switch to Fedlead, open Manage Studies; Export enabled with the same tooltip
  7. Fedlead exports the default list: file name, headers, data rows equal the UI total

Needs a study matching autoQA / AutoTest-Program / Active / Open on the profile (same as TC08).
Expected tooltips, CSV headers and file name pattern live on StudiesListPage (STUDIES_EXPORT_*).
"""

from __future__ import annotations

import logging
import time

import pytest
from playwright.sync_api import expect

from crdc_pw.auth import switch_user
from crdc_pw.hub import Hub
from crdc_pw.pages.studies import (
    STUDIES_EXPORT_TOOLTIP_EMPTY,
    STUDIES_EXPORT_TOOLTIP_ENABLED,
    StudiesListPage,
)
from crdc_pw.utils.ui_helpers import verify_tooltip_on_hover_page, wait_for_button_stable

log = logging.getLogger("crdc_pw.tc_crdcdh_3913")

pytestmark = pytest.mark.CRDC_Auxiliary

STUDY_TOKEN = "autoQA"


def test_TC01_CRDCDH_3913_ManageStudiesCsvExport(hub: Hub) -> None:
    studies = StudiesListPage(hub)

    # 1. Admin: open Manage Studies, default list has rows, export UI is enabled
    studies.open()
    expect(studies.container).to_be_visible()
    expect(studies.add_study).to_be_visible()
    studies.wait_for_table_settled()
    expect(studies.export_button.first).to_be_visible()
    wait_for_button_stable(studies.export_button, enabled=True)
    expect(studies.export_button.first).to_be_enabled()
    verify_tooltip_on_hover_page(studies, studies.export_tooltip, STUDIES_EXPORT_TOOLTIP_ENABLED)

    # 2. No-match filter: total 0, export disabled, empty-state tooltip
    studies.apply_filters(study_name=f"CRDCDH3913-no-match-{int(time.time() * 1000)}")
    assert studies.table_total() == 0, "no-match filter should leave 0 entries"
    wait_for_button_stable(studies.export_button, enabled=False)
    expect(studies.export_button.first).to_be_disabled()
    verify_tooltip_on_hover_page(studies, studies.export_tooltip, STUDIES_EXPORT_TOOLTIP_EMPTY)

    # 3. Reset, then the QA fixture filters
    studies.reset_filters()
    studies.apply_filters(
        study_name=STUDY_TOKEN, program="AutoTest-Program", status="Active", access_type="Open"
    )
    filtered_total = studies.table_total()
    assert filtered_total > 0, (
        f"expected studies for {STUDY_TOKEN}/AutoTest-Program/Active/Open; table total={filtered_total}"
    )

    # 4. More rows than one page: the CSV must still hold all of them
    if filtered_total > 10:
        studies.change_rows_per_page(10)

    # 5. Export and check the file
    admin_csv = studies.export_csv()
    studies.verify_export_csv(admin_csv, ui_total=filtered_total, row_contains=STUDY_TOKEN)

    # 6. Fedlead: export UI on the default list
    switch_user(hub, "Fedlead")
    studies.open()
    studies.wait_for_table_settled()
    expect(studies.export_button.first).to_be_visible()
    wait_for_button_stable(studies.export_button, enabled=True)
    expect(studies.export_button.first).to_be_enabled()
    verify_tooltip_on_hover_page(studies, studies.export_tooltip, STUDIES_EXPORT_TOOLTIP_ENABLED)

    # 7. Fedlead exports the default list
    fed_total = studies.table_total()
    fed_csv = studies.export_csv()
    studies.verify_export_csv(fed_csv, ui_total=fed_total)
    log.info("PASS CRDCDH-3913 TC01: Admin %s rows, Fedlead %s rows", filtered_total, fed_total)
