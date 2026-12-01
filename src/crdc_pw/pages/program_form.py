"""Add/Edit Program form (a different screen from the Manage Programs list).

Tests: ProgramsListPage.click_add() or edit_row(name), then ProgramFormPage(hub).
"""

from __future__ import annotations

import logging

from playwright.sync_api import Locator
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

from crdc_pw.pages.base import BasePage

log = logging.getLogger("crdc_pw.program_form")

PROGRAM_ADDED_SUCCESS = "This program has been successfully added."
PROGRAM_DUPLICATE_NAME = "An organization with the same name already exists"

_CONTAINER = "CRDC/AILocators/Programs/Detail/Container"
_NAME = "CRDC/AILocators/Programs/Detail/ProgramName-TxtBx"
_ABBREVIATION = "CRDC/AILocators/Programs/Detail/Abbreviation-TxtBx"
_DESCRIPTION = "CRDC/AILocators/Programs/Detail/Description-TxtBx"
_CONCIERGE_DDN = "CRDC/AILocators/Programs/Detail/DataConcierge-Ddn"
_CONCIERGE_OPTION = "CRDC/AILocators/Programs/Detail/DataConcierge-Option"
_STATUS_DDN = "CRDC/AILocators/Programs/Detail/Status-Ddn"
_STATUS_OPTION = "CRDC/AILocators/Programs/Detail/Status-Option"
_SAVE = "CRDC/AILocators/Programs/Detail/Save-Btn"
_CANCEL = "CRDC/AILocators/Programs/Detail/Cancel-Btn"
_SUCCESS = "CRDC/AILocators/Programs/Detail/ProgramAddedSuccess-Msg"
_DUPLICATE = "CRDC/AILocators/Programs/Detail/DuplicateNameError-Msg"


class ProgramFormPage(BasePage):
    @property
    def container(self) -> Locator:
        return self._loc(_CONTAINER)

    def wait_until_ready(self) -> None:
        """Block until the Add/Edit Program form is on screen."""
        self.container.wait_for(state="visible")

    def fill(
        self,
        *,
        name: str | None = None,
        abbreviation: str | None = None,
        description: str | None = None,
        data_concierge: str | None = None,
        status: str | None = None,
        only_provided: bool = False,
        skip_status: bool = False,
    ) -> None:
        """Fill the form. only_provided skips blank fields (Edit). skip_status is Add (Katalon)."""
        name = self._trim(name)
        abbreviation = self._trim(abbreviation)
        description = self._trim(description)
        data_concierge = self._trim(data_concierge)
        status = self._trim(status)
        if not only_provided or name:
            self._fill_input(_NAME, name)
        if not only_provided or abbreviation:
            self._fill_input(_ABBREVIATION, abbreviation)
        if not only_provided or description:
            self._fill_input(_DESCRIPTION, description)
        if data_concierge:
            self._select_dropdown(
                self._loc(_CONCIERGE_DDN), self._loc(_CONCIERGE_OPTION, concierge=data_concierge)
            )
        if not skip_status and status:
            ddn = self._loc(_STATUS_DDN).first
            if ddn.is_enabled():
                self._select_dropdown(ddn, self._loc(_STATUS_OPTION, status=status))

    def save(self) -> None:
        log.info("Program form: Save")
        self._loc(_SAVE).first.click()

    def cancel(self) -> None:
        log.info("Program form: Cancel")
        self._loc(_CANCEL).first.click()

    def assert_created(self) -> None:
        """Success snackbar after Add. Duplicate name is a failure (timestamped names should be unique)."""
        success = self._loc(_SUCCESS).first
        try:
            success.wait_for(state="visible", timeout=10_000)
            log.info("Program form: %s", PROGRAM_ADDED_SUCCESS)
            return
        except PlaywrightTimeoutError:
            pass
        duplicate = self._loc(_DUPLICATE).first
        if duplicate.count() and duplicate.is_visible():
            raise AssertionError(f"Program create failed: {PROGRAM_DUPLICATE_NAME}")
        raise AssertionError(
            f"expected {PROGRAM_ADDED_SUCCESS!r} after Save; neither success nor duplicate message appeared"
        )

    def read_fields(self) -> dict[str, str]:
        """Current name, abbreviation, description and status on the form."""
        return {
            "name": self._input_value(_NAME),
            "abbreviation": self._input_value(_ABBREVIATION),
            "description": self._input_value(_DESCRIPTION),
            "status": (self._loc(_STATUS_DDN).first.inner_text() or "").strip(),
        }

    def _fill_input(self, path: str, value: str | None) -> None:
        if not value:
            return
        self._field(path).fill(value)

    def _input_value(self, path: str) -> str:
        return (self._field(path).input_value() or "").strip()

    def _field(self, path: str) -> Locator:
        loc = self._loc(path).first
        loc.wait_for(state="visible")
        nested = loc.locator("input, textarea")
        return nested.first if nested.count() else loc
