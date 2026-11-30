"""Add/Edit Study form (a different screen from the Manage Studies list).

Tests: StudiesListPage.click_add() or edit_row(name), then StudyFormPage(hub).
Katalon fillStudyForm: accessTypes matching is substring "open" / "controlled".
"""

from __future__ import annotations

import logging

from playwright.sync_api import Locator

from crdc_pw.pages.base import BasePage

log = logging.getLogger("crdc_pw.study_form")

_CONTAINER = "CRDC/AILocators/Studies/Detail/Container"
_FORM = "CRDC/AILocators/Studies/Detail/Form"
_NAME = "CRDC/AILocators/Studies/Detail/StudyName-TxtBx"
_ACRONYM = "CRDC/AILocators/Studies/Detail/Abbreviation-TxtBx"
_GPA = "CRDC/AILocators/Studies/Detail/GPAName-TxtBx"
_DBGAP = "CRDC/AILocators/Studies/Detail/DbGaPID-TxtBx"
_PI = "CRDC/AILocators/Studies/Detail/PI-TxtBx"
_ORCID = "CRDC/AILocators/Studies/Detail/ORCID-TxtBx"
_PROGRAM_DDN = "CRDC/AILocators/Studies/Detail/Program-Ddn"
_PROGRAM_OPTION = "CRDC/AILocators/Studies/Detail/Program-Option"
_OPEN = "CRDC/AILocators/Studies/Detail/OpenAccess-Chkbx"
_CONTROLLED = "CRDC/AILocators/Studies/Detail/ControlledAccess-Chkbx"
_SAME_AS = "CRDC/AILocators/Studies/Detail/SameAsProgramContact-Chkbx"
_SAVE = "CRDC/AILocators/Studies/Detail/Save-Btn"
_CANCEL = "CRDC/AILocators/Studies/Detail/Cancel-Btn"


class StudyFormPage(BasePage):
    @property
    def container(self) -> Locator:
        return self._loc(_CONTAINER)

    def wait_until_ready(self) -> None:
        """Block until the Add/Edit Study form container is on screen."""
        self.container.wait_for(state="visible")
        form = self._loc(_FORM)
        if form.count():
            form.first.wait_for(state="visible")

    def fill(
        self,
        *,
        name: str | None = None,
        acronym: str | None = None,
        gpa: str | None = None,
        dbgap: str | None = None,
        pi_name: str | None = None,
        orcid: str | None = None,
        program: str | None = None,
        access_types: str | None = None,
        same_as_program_contact: bool | None = None,
        only_provided: bool = False,
    ) -> None:
        """Fill the form. only_provided skips blank fields (Edit). access_types: Open and/or Controlled.

        Add defaults Same as program contact on (Katalon fillStudyForm).
        """
        name = self._trim(name)
        acronym = self._trim(acronym)
        gpa = self._trim(gpa)
        dbgap = self._trim(dbgap)
        pi_name = self._trim(pi_name)
        orcid = self._trim(orcid)
        program = self._trim(program)
        access_types = self._trim(access_types)
        if not only_provided or name:
            self._fill_input(_NAME, name)
        if not only_provided or acronym:
            self._fill_input(_ACRONYM, acronym)
        if access_types:
            lowered = access_types.lower()
            self._set_checkbox(_OPEN, "open" in lowered)
            self._set_checkbox(_CONTROLLED, "controlled" in lowered)
        if not only_provided or dbgap:
            self._fill_input(_DBGAP, dbgap)
        if not only_provided or gpa:
            self._fill_input(_GPA, gpa)
        if not only_provided or pi_name:
            self._fill_input(_PI, pi_name)
        if not only_provided or orcid:
            self._fill_input(_ORCID, orcid)
        if program:
            self._select_program(program)
        if not only_provided:
            self._set_checkbox(_SAME_AS, True if same_as_program_contact is None else same_as_program_contact)
        elif same_as_program_contact is not None:
            self._set_checkbox(_SAME_AS, same_as_program_contact)

    def save(self) -> None:
        log.info("Study form: Save")
        self._loc(_SAVE).first.click()

    def cancel(self) -> None:
        log.info("Study form: Cancel")
        self._loc(_CANCEL).first.click()

    def read_fields(self) -> dict[str, str]:
        """Current name, acronym, GPA, dbGaP, program and access checkboxes on the form."""
        return {
            "name": self._input_value(_NAME),
            "acronym": self._input_value(_ACRONYM),
            "gpa": self._input_value(_GPA),
            "dbgap": self._input_value(_DBGAP),
            "program": self._input_value(_PROGRAM_DDN) or (self._loc(_PROGRAM_DDN).first.inner_text() or "").strip(),
            "open": "true" if self._checkbox_checked(_OPEN) else "false",
            "controlled": "true" if self._checkbox_checked(_CONTROLLED) else "false",
        }

    def _select_program(self, program: str) -> None:
        """Open the Program Autocomplete, type to filter, then click the matching option.

        The QA list is long; clicking an unfiltered option can hit a different visible row.
        """
        ddn = self._loc(_PROGRAM_DDN).first
        ddn.wait_for(state="visible")
        box = ddn.locator("input")
        target = box.first if box.count() else ddn
        target.click()
        target.fill("")
        target.press_sequentially(program, delay=20)
        option = self._loc(_PROGRAM_OPTION, program=program)
        option.first.wait_for(state="visible")
        option.first.click()
        shown = (target.input_value() or ddn.inner_text() or "").strip()
        if program not in shown:
            raise AssertionError(f"Program dropdown shows {shown!r} after selecting {program!r}")
        log.info("Study form Program selected: %s", program)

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

    def _set_checkbox(self, path: str, checked: bool) -> None:
        loc = self._loc(path).first
        loc.wait_for(state="visible")
        box = loc.locator("input[type='checkbox']")
        target = box.first if box.count() else loc
        if checked:
            target.check()
        else:
            target.uncheck()

    def _checkbox_checked(self, path: str) -> bool:
        loc = self._loc(path).first
        box = loc.locator("input[type='checkbox']")
        target = box.first if box.count() else loc
        return bool(target.is_checked())
