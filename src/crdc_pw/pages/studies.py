"""Manage Studies list screen.

Tests construct this from hub (StudiesListPage(hub)), then:
  open()            — header user menu → Manage Studies
  apply_filters()   — type/select any of study name, program, dbGaP, status, access
  read_table_rows() — current table as lists of cell text
  click_add()       — Add Study (form is StudyFormPage)
  edit_row(name)    — filter, then Edit on the matching row (form is StudyFormPage)
  reset_filters(), table_total(), export_csv(), read_export_csv(), verify_export_csv() — CSV export (CRDCDH-3913)
  assert_export_tooltip() — hover Export and check the enabled or empty-list tooltip

YAML paths stay on this page. Tests use studies.container / studies.add_study.
"""

from __future__ import annotations

import csv
import logging
import re
from pathlib import Path

from playwright.sync_api import Locator

from crdc_pw.locators.loader import repo_root
from crdc_pw.pages.base import BasePage
from crdc_pw.pages.header import HeaderPage
from crdc_pw.utils.ui_helpers import verify_tooltip_on_hover_page

log = logging.getLogger("crdc_pw.studies")

_EXPORT_TOOLTIP_ENABLED = "Export the current list of Studies to CSV."
_EXPORT_TOOLTIP_EMPTY = "No results to export. No studies match your filters."
_EXPORT_CSV_HEADERS = [
    "Name",
    "Acronym",
    "dbGaPID",
    "Access Type",
    "Principal Investigator",
    "ORCID",
    "Program",
    "Data Concierge",
    "Status",
    "Created Date",
]
_EXPORT_CSV_NAME_PATTERN = re.compile(
    r"^crdc-manage-studies-\d{4}-\d{2}-\d{2}-\d{2}-\d{2}-\d{2}\.csv$"
)

_DOWNLOAD_DIR = repo_root() / "test-results" / "downloads"
_EXPORT_BTN = "CRDC/AILocators/Studies/List/ExportStudies-Btn"
_EXPORT_TOOLTIP = "CRDC/AILocators/Studies/List/ExportStudies-Tooltip"

_CONTAINER = "CRDC/AILocators/Studies/List/Container"
_ADD_STUDY = "CRDC/AILocators/Studies/List/AddStudy-Btn"
_TABLE_ROW = "CRDC/AILocators/GenericTable/TableRow"
_STUDY_NAME = "CRDC/AILocators/Studies/List/Filters/StudyName-TxtBx"
_PROGRAM_DDN = "CRDC/AILocators/Studies/List/Filters/Program-Ddn"
_PROGRAM_OPTION = "CRDC/AILocators/Studies/List/Filters/Program-Option"
_DBGAP = "CRDC/AILocators/Studies/List/Filters/DbGaPID-TxtBx"
_STATUS_DDN = "CRDC/AILocators/Studies/List/Filters/Status-Ddn"
_STATUS_OPTION = "CRDC/AILocators/Studies/List/Filters/Status-Option"
_ACCESS_DDN = "CRDC/AILocators/Studies/List/Filters/AccessType-Ddn"
_ACCESS_OPTION = "CRDC/AILocators/Studies/List/Filters/AccessType-Option"


class StudiesListPage(BasePage):
    @property
    def container(self) -> Locator:
        return self._loc(_CONTAINER)

    @property
    def add_study(self) -> Locator:
        return self._loc(_ADD_STUDY)

    def open(self) -> None:
        """Click username → Manage Studies, then wait until the list container is visible."""
        log.info("Navigate: Manage Studies")
        HeaderPage(self._hub).open_manage_studies()
        self.wait_until_ready()
        log.info("Manage Studies list page loaded")

    def wait_until_ready(self) -> None:
        """Block until the Manage Studies page container is on screen (Hub default timeout)."""
        self.container.wait_for(state="visible")

    def row_count(self) -> int:
        """How many data rows are in the table right now (no wait)."""
        return self._loc(_TABLE_ROW).count()

    def fill_study_name(self, value: str) -> None:
        """Type into the Study Name filter. Fails if the box is not there."""
        self._loc(_STUDY_NAME).first.fill(value)

    def fill_dbgap(self, value: str) -> None:
        """Type into the dbGaP ID filter. Fails if the box is not there."""
        self._loc(_DBGAP).first.fill(value)

    def select_program(self, program: str) -> None:
        """Open the Program dropdown and click that option."""
        self._select_dropdown(self._loc(_PROGRAM_DDN), self._loc(_PROGRAM_OPTION, program=program))

    def select_status(self, status: str) -> None:
        """Open the Status dropdown and click that option."""
        self._select_dropdown(self._loc(_STATUS_DDN), self._loc(_STATUS_OPTION, status=status))

    def select_access_type(self, access_type: str) -> None:
        """Open the Access Type dropdown and click that option."""
        self._select_dropdown(
            self._loc(_ACCESS_DDN), self._loc(_ACCESS_OPTION, accessType=access_type)
        )

    def apply_filters(
        self,
        study_name: str | None = None,
        program: str | None = None,
        dbgap: str | None = None,
        status: str | None = None,
        access_type: str | None = None,
    ) -> None:
        """Fill/select only the filters that have a value, then wait for the table to reload.

        Blank or None arguments are skipped, same as Katalon applyManageStudiesFilters.
        """
        study_name = self._trim(study_name)
        program = self._trim(program)
        dbgap = self._trim(dbgap)
        status = self._trim(status)
        access_type = self._trim(access_type)
        if not any((study_name, program, dbgap, status, access_type)):
            log.info("Apply Manage Studies filters: no criteria; skipping")
            return
        log.info(
            "Apply Manage Studies filters: studyName=%r program=%r dbGaP=%r status=%r accessType=%r",
            study_name,
            program,
            dbgap,
            status,
            access_type,
        )
        rows = self._loc(_TABLE_ROW)
        before = self._table_fingerprint(rows)
        if study_name:
            self.fill_study_name(study_name)
        if program:
            self.select_program(program)
        if dbgap:
            self.fill_dbgap(dbgap)
        if status:
            self.select_status(status)
        if access_type:
            self.select_access_type(access_type)
        self.wait_for_generic_table_settled(rows, previous=before)
        log.info("Apply Manage Studies filters: completed")

    def wait_for_table_settled(self) -> None:
        """Wait until the table spinner is gone. Used after open when no filter ran."""
        self.wait_for_generic_table_settled()

    def click_add(self) -> None:
        """Open the Add Study form. Caller then uses StudyFormPage."""
        log.info("Manage Studies: Add Study")
        self.add_study.first.click()

    def edit_row(self, name: str) -> None:
        """Filter by study name, then click Edit on the matching row (Katalon editExistingStudy).

        One filtered row is taken as the match. Otherwise exact/contains in any cell, then the
        truncated first-cell prefix (len >= 10 and the search name contains that prefix).
        """
        search = (name or "").strip()
        if not search:
            raise AssertionError("edit_row: study name is empty")
        log.info("Manage Studies: Edit row %r", search)
        current = (self._loc(_STUDY_NAME).first.input_value() or "").strip()
        if current == search:
            self.wait_for_table_settled()
        else:
            self.apply_filters(study_name=search)
        idx = self._index_of_named_row(search)
        row = self._loc(_TABLE_ROW).nth(idx)
        row.locator("xpath=.//button[contains(normalize-space(.), 'Edit')]").first.click()

    def _index_of_named_row(self, name: str) -> int:
        rows = self._loc(_TABLE_ROW)
        rows.first.wait_for(state="visible")
        cells_list = self._read_table_rows_full_text(rows)
        if len(cells_list) == 1:
            return 0
        for i, cells in enumerate(cells_list):
            if _row_matches_name(cells, name):
                return i
        raise AssertionError(f"no Manage Studies row for {name!r}")

    def read_table_rows(self) -> list[list[str]]:
        """Each visible data row as a list of td text (header order). Empty list if none."""
        self.wait_for_table_settled()
        return self._read_table_rows_full_text(self._loc(_TABLE_ROW))

    # --- reset, total and CSV export (CRDCDH-3913) ---

    @property
    def export_button(self) -> Locator:
        return self._loc(_EXPORT_BTN)

    @property
    def export_tooltip(self) -> Locator:
        """Tooltip trigger wrapper. Hover this, not the button: a disabled button gets no hover."""
        return self._loc(_EXPORT_TOOLTIP)

    def assert_export_tooltip(self, *, empty: bool) -> None:
        """Hover the Export wrapper and check its tooltip.

        empty=False: the list has rows. empty=True: no study matches the filters.
        """
        expected = _EXPORT_TOOLTIP_EMPTY if empty else _EXPORT_TOOLTIP_ENABLED
        verify_tooltip_on_hover_page(self, self.export_tooltip, expected)

    def reset_filters(self) -> None:
        """Back to the list defaults: blank name and dbGaP, Program All, Status Active, Access All.

        apply_filters skips blank values, so it cannot clear the text boxes (Katalon
        resetManageStudiesFilters).
        """
        log.info("Reset Manage Studies filters")
        rows = self._loc(_TABLE_ROW)
        before = self._table_fingerprint(rows)
        self._loc(_STUDY_NAME).first.fill("")
        self._loc(_DBGAP).first.fill("")
        self.select_program("All")
        self.select_status("Active")
        self.select_access_type("All")
        self.wait_for_generic_table_settled(rows, previous=before)

    def table_total(self) -> int:
        """Total entries from the "from-to of total" label after the table settles; 0 if no label."""
        self.wait_for_table_settled()
        shown = self.read_displayed_rows()
        return shown.total if shown else 0

    def export_csv(self, *, timeout_s: float = 60) -> Path:
        """Click Export and save the download under test-results/downloads with the Hub's file name.

        Uses the download event, so the shared Downloads folder is not touched or cleared.
        """
        _DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)
        with self.page.expect_download(timeout=timeout_s * 1000) as download_info:
            self.export_button.first.click()
        download = download_info.value
        name = download.suggested_filename or "crdc-manage-studies-export.csv"
        dest = _DOWNLOAD_DIR / name
        download.save_as(dest)
        log.info("Manage Studies export saved: %s", name)
        return dest

    @staticmethod
    def read_export_csv(path: Path) -> list[list[str]]:
        """Rows of an exported CSV; the first row is the header. Blank rows are dropped."""
        with path.open(newline="", encoding="utf-8-sig") as handle:
            return [row for row in csv.reader(handle) if any(cell.strip() for cell in row)]

    def verify_export_csv(self, path: Path, *, ui_total: int, row_contains: str | None = None) -> None:
        """Check an exported CSV and raise one AssertionError listing every mismatch.

        File name, header columns (no Action) and data row count against ui_total are always
        checked. row_contains, when given by the test, must appear in Name or Acronym of every
        data row (case-insensitive).
        """
        problems: list[str] = []
        if not _EXPORT_CSV_NAME_PATTERN.match(path.name):
            problems.append(f"file name {path.name!r} does not match crdc-manage-studies-YYYY-MM-DD-HH-mm-ss.csv")
        rows = self.read_export_csv(path)
        if not rows:
            raise AssertionError(f"Manage Studies export {path.name} has no header row")
        headers, data = rows[0], rows[1:]
        if "Action" in headers:
            problems.append("CSV must not export the Action column")
        if headers != _EXPORT_CSV_HEADERS:
            problems.append(f"headers {headers} != expected {_EXPORT_CSV_HEADERS}")
        if len(data) != ui_total:
            problems.append(f"CSV has {len(data)} data rows, UI total is {ui_total}")
        if row_contains:
            needle = row_contains.lower()
            missing = [
                row[0] if row else ""
                for row in data
                if needle not in (row[0] if len(row) > 0 else "").lower()
                and needle not in (row[1] if len(row) > 1 else "").lower()
            ]
            if missing:
                problems.append(f"{len(missing)} row(s) without {row_contains!r} in Name or Acronym: {missing}")
        log.info(
            "Manage Studies export check | file=%s rows=%s ui_total=%s | %s",
            path.name,
            len(data),
            ui_total,
            "Pass" if not problems else "Fail",
        )
        if problems:
            raise AssertionError(f"Manage Studies export {path.name}: " + "; ".join(problems))


def _row_matches_name(cells: list[str], name: str) -> bool:
    if any(name in (cell or "") for cell in cells):
        return True
    first = (cells[0] if cells else "") or ""
    return len(first) >= 10 and first in name
