"""Manage Institutions list screen.

Tests construct this from hub (InstitutionsListPage(hub)), then:
  open()        — header user menu → Manage Institutions
  table_total() — pagination "from-to of total"

YAML paths stay on this page. No Add/Edit institution helpers (not used by TC16).
Katalon TC16 does not apply a Status filter; Mongo still counts Active institutions.
"""

from __future__ import annotations

import logging

from playwright.sync_api import Locator

from crdc_pw.pages.base import BasePage
from crdc_pw.pages.header import HeaderPage

log = logging.getLogger("crdc_pw.institutions")

_CONTAINER = "CRDC/AILocators/Institutions/List/Container"


class InstitutionsListPage(BasePage):
    @property
    def container(self) -> Locator:
        return self._loc(_CONTAINER)

    def open(self) -> None:
        """Click username → Manage Institutions, then wait until the list container is visible."""
        log.info("Navigate: Manage Institutions")
        HeaderPage(self._hub).open_manage_institutions()
        self.wait_until_ready()
        log.info("Manage Institutions list page loaded")

    def wait_until_ready(self) -> None:
        """Block until the Manage Institutions page container is on screen (Hub default timeout)."""
        self.container.wait_for(state="visible")

    def wait_for_table_settled(self) -> None:
        """Wait until the table spinner is gone. Used after open when no filter ran."""
        self.wait_for_generic_table_settled()

    def table_total(self) -> int:
        """Total entries from the "from-to of total" label after the table settles; 0 if no label."""
        self.wait_for_table_settled()
        shown = self.read_displayed_rows()
        return shown.total if shown else 0
