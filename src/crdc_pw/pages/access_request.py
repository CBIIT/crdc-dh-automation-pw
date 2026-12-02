"""Request Access dialog on User Profile (CRDCDH-2175).

Tests construct AccessRequestDialog(hub) after Profile is open, then:
  assert_tooltip()     — hover Request Access
  open()               — click Request Access and wait for the dialog
  field readers        — Studies / Institution / Organization / errors / option lists
  type_institution()   — type into the Institution input and return the value
  cancel()             — Cancel; never Submit

YAML paths stay on this page. Asserts stay in the test.
"""

from __future__ import annotations

import logging

from playwright.sync_api import Error, Locator
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

from crdc_pw.pages.base import BasePage
from crdc_pw.utils.ui_helpers import verify_tooltip_on_hover_page

log = logging.getLogger("crdc_pw.access_request")

_REQUEST_ACCESS = "CRDC/AILocators/AccessRequest/RequestAccess-Btn"
_DIALOG = "CRDC/AILocators/AccessRequest/Dialog"
_STUDIES_DDN = "CRDC/AILocators/AccessRequest/Studies-Ddn"
_STUDIES_ASTERISK = "CRDC/AILocators/AccessRequest/Studies-Asterisk"
_STUDIES_OPTION = "CRDC/AILocators/AccessRequest/Studies-Ddn-Option"
_STUDIES_ERROR = "CRDC/AILocators/AccessRequest/Studies-Error"
_STUDIES_BACKDROP = "CRDC/AILocators/AccessRequest/Studies-Menu-Backdrop"
_INSTITUTION_DDN = "CRDC/AILocators/AccessRequest/Institution-Ddn"
_INSTITUTION_TXT = "CRDC/AILocators/AccessRequest/Institution-TxtBx"
_INSTITUTION_ASTERISK = "CRDC/AILocators/AccessRequest/Institution-Asterisk"
_INSTITUTION_OPTION = "CRDC/AILocators/AccessRequest/Institution-Ddn-Option"
_INSTITUTION_ERROR = "CRDC/AILocators/AccessRequest/Institution-Error"
_ORGANIZATION = "CRDC/AILocators/AccessRequest/Organization-Fld"
_SUBMIT = "CRDC/AILocators/AccessRequest/Submit-Btn"
_CANCEL = "CRDC/AILocators/AccessRequest/Cancel-Btn"

_TOOLTIP = "Request role change, study access, or institution update."


class AccessRequestDialog(BasePage):
    def assert_tooltip(self) -> None:
        """Hover Request Access and check the tooltip (Katalon verifyTooltipOnHover)."""
        btn = self._loc(_REQUEST_ACCESS).first
        btn.wait_for(state="visible")
        verify_tooltip_on_hover_page(self, btn, _TOOLTIP)

    def open(self) -> None:
        """Click Request Access and wait until the dialog is visible."""
        log.info("Open Request Access dialog")
        btn = self._loc(_REQUEST_ACCESS).first
        btn.wait_for(state="visible")
        btn.click()
        self._loc(_DIALOG).wait_for(state="visible")
        log.info("Request Access dialog open")

    def is_dialog_open(self) -> bool:
        """True if the Request Access dialog is present (Katalon fastElementPresent 3s)."""
        return self._present(_DIALOG, timeout_ms=3_000)

    def studies_present(self) -> bool:
        return self._present(_STUDIES_DDN)

    def studies_asterisk_visible(self) -> bool:
        return self._visible(_STUDIES_ASTERISK)

    def institution_present(self) -> bool:
        return self._present(_INSTITUTION_TXT)

    def institution_asterisk_visible(self) -> bool:
        return self._visible(_INSTITUTION_ASTERISK)

    def organization_present(self) -> bool:
        """True if the removed Organization field is still on the dialog."""
        return self._present(_ORGANIZATION, timeout_ms=3_000)

    def click_submit(self) -> None:
        """Click Submit. Caller asserts helpers; this never waits for the dialog to close."""
        btn = self._loc(_SUBMIT).first
        btn.wait_for(state="visible")
        btn.click()

    def institution_error_text(self) -> str:
        return (self._loc(_INSTITUTION_ERROR).first.inner_text() or "").strip()

    def studies_error_text(self) -> str:
        return (self._loc(_STUDIES_ERROR).first.inner_text() or "").strip()

    def read_study_option_labels(self) -> list[str]:
        """Open Studies, return option labels. Caller closes the menu with close_studies_menu."""
        self._loc(_STUDIES_DDN).first.click()
        opts = self._loc(_STUDIES_OPTION)
        opts.first.wait_for(state="visible")
        return self._option_labels(opts)

    def close_studies_menu(self) -> None:
        """Click the MUI backdrop so the Studies list closes (do not send Escape)."""
        backdrop = self._loc(_STUDIES_BACKDROP).first
        backdrop.click()
        self._loc(_STUDIES_OPTION).first.wait_for(state="hidden")

    def read_institution_option_labels(self) -> list[str]:
        """Open Institution, return option labels (Arrow Down if the list did not open on click)."""
        box = self._loc(_INSTITUTION_TXT).first
        box.click()
        opts = self._loc(_INSTITUTION_OPTION)
        try:
            opts.first.wait_for(state="visible", timeout=5_000)
        except PlaywrightTimeoutError:
            box.press("ArrowDown")
            opts.first.wait_for(state="visible")
        return self._option_labels(opts)

    def type_institution(self, value: str) -> str:
        """Type into Institution and return the input value (type-in when not in the list)."""
        box = self._loc(_INSTITUTION_TXT).first
        box.fill(value)
        return (box.input_value() or "").strip()

    def cancel(self) -> None:
        """Click Cancel and wait until the dialog is gone. No-op if Cancel is not there."""
        cancel = self._loc(_CANCEL).first
        try:
            cancel.wait_for(state="visible", timeout=5_000)
        except PlaywrightTimeoutError:
            log.info("Request Access Cancel: button not present")
            return
        log.info("Request Access: Cancel")
        cancel.click()
        try:
            self._loc(_DIALOG).wait_for(state="hidden")
        except PlaywrightTimeoutError:
            log.info("Request Access Cancel: dialog still present")

    def _present(self, path: str, *, timeout_ms: int | None = None) -> bool:
        ms = self.DEFAULT_MS if timeout_ms is None else timeout_ms
        loc = self._loc(path).first
        try:
            loc.wait_for(state="attached", timeout=ms)
            return True
        except (PlaywrightTimeoutError, Error):
            return False

    def _visible(self, path: str, *, timeout_ms: int | None = None) -> bool:
        ms = self.DEFAULT_MS if timeout_ms is None else timeout_ms
        loc = self._loc(path).first
        try:
            loc.wait_for(state="visible", timeout=ms)
            return loc.is_visible()
        except (PlaywrightTimeoutError, Error):
            return False

    @staticmethod
    def _option_labels(opts: Locator) -> list[str]:
        names = [" ".join((text or "").split()) for text in opts.all_inner_texts()]
        return [name for name in names if name]
