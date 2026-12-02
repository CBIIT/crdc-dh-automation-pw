"""Manage Programs list screen.

Tests construct this from hub (ProgramsListPage(hub)), then:
  open()            — header user menu → Manage Programs
  apply_filters()   — type program name and/or study name
  read_table_rows() — current table as lists of cell text
  click_add()       — Add Program (form is ProgramFormPage)
  edit_row(name)    — filter, then Edit on the matching row (form is ProgramFormPage)
  table_total()     — pagination "from-to of total"

YAML paths stay on this page. Tests use programs.container / programs.add_program.
"""

from __future__ import annotations

import logging

from playwright.sync_api import Locator

from crdc_pw.pages.base import BasePage
from crdc_pw.pages.header import HeaderPage

log = logging.getLogger("crdc_pw.programs")

_CONTAINER = "CRDC/AILocators/Programs/List/Container"
_ADD_PROGRAM = "CRDC/AILocators/Programs/List/AddProgram-Btn"
_TABLE_ROW = "CRDC/AILocators/GenericTable/TableRow"
_PROGRAM_NAME = "CRDC/AILocators/Programs/List/Filters/ProgramName-TxtBx"
_STUDY_NAME = "CRDC/AILocators/Programs/List/Filters/StudyName-TxtBx"


class ProgramsListPage(BasePage):
    @property
    def container(self) -> Locator:
        return self._loc(_CONTAINER)

    @property
    def add_program(self) -> Locator:
        return self._loc(_ADD_PROGRAM)

    def open(self) -> None:
        """Click username → Manage Programs, then wait until the list container is visible."""
        log.info("Navigate: Manage Programs")
        HeaderPage(self._hub).open_manage_programs()
        self.wait_until_ready()
        log.info("Manage Programs list page loaded")

    def wait_until_ready(self) -> None:
        """Block until the Manage Programs page container is on screen (Hub default timeout)."""
        self.container.wait_for(state="visible")

    def row_count(self) -> int:
        """How many data rows are in the table right now (no wait)."""
        return self._loc(_TABLE_ROW).count()

    def fill_program_name(self, value: str) -> None:
        """Type into the Program Name filter. Fails if the box is not there."""
        self._loc(_PROGRAM_NAME).first.fill(value)

    def fill_study_name(self, value: str) -> None:
        """Type into the Study Name filter. Fails if the box is not there."""
        self._loc(_STUDY_NAME).first.fill(value)

    def apply_filters(
        self,
        program_name: str | None = None,
        study_name: str | None = None,
    ) -> None:
        """Fill only the filters that have a value, then wait for the table to reload.

        Blank or None arguments are skipped, same as Katalon applyManageProgramsFilters.
        """
        program_name = self._trim(program_name)
        study_name = self._trim(study_name)
        if not any((program_name, study_name)):
            log.info("Apply Manage Programs filters: no criteria; skipping")
            return
        log.info(
            "Apply Manage Programs filters: programName=%r studyName=%r",
            program_name,
            study_name,
        )
        rows = self._loc(_TABLE_ROW)
        before = self._table_fingerprint(rows)
        if program_name:
            self.fill_program_name(program_name)
        if study_name:
            self.fill_study_name(study_name)
        self.wait_for_generic_table_settled(rows, previous=before)
        log.info("Apply Manage Programs filters: completed")

    def wait_for_table_settled(self) -> None:
        """Wait until the table spinner is gone. Used after open when no filter ran."""
        self.wait_for_generic_table_settled()

    def table_total(self) -> int:
        """Total entries from the "from-to of total" label after the table settles; 0 if no label."""
        self.wait_for_table_settled()
        shown = self.read_displayed_rows()
        return shown.total if shown else 0

    def read_table_rows(self) -> list[list[str]]:
        """Each visible data row as a list of td text (header order). Empty list if none."""
        self.wait_for_table_settled()
        return self._read_table_rows_full_text(self._loc(_TABLE_ROW))

    def click_add(self) -> None:
        """Open the Add Program form. Caller then uses ProgramFormPage."""
        log.info("Manage Programs: Add Program")
        self.add_program.first.click()

    def edit_row(self, name: str) -> None:
        """Filter by program name, then click Edit on the matching row (Katalon editExistingProgram).

        One filtered row is taken as the match. Otherwise exact/contains in any cell, then the
        truncated first-cell prefix (len >= 10 and the search name contains that prefix).
        """
        search = (name or "").strip()
        if not search:
            raise AssertionError("edit_row: program name is empty")
        log.info("Manage Programs: Edit row %r", search)
        current = (self._loc(_PROGRAM_NAME).first.input_value() or "").strip()
        if current == search:
            self.wait_for_table_settled()
        else:
            self.apply_filters(program_name=search)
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
            if cells and cells[0] == name:
                return i
        for i, cells in enumerate(cells_list):
            if _row_matches_name(cells, name):
                return i
        raise AssertionError(f"no Manage Programs row for {name!r}")


def _row_matches_name(cells: list[str], name: str) -> bool:
    if any(name in (cell or "") for cell in cells):
        return True
    first = (cells[0] if cells else "") or ""
    return len(first) >= 10 and first in name
