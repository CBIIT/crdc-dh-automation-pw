"""Katalon: Test Cases/CRDC/Pbac/CRDCDH-502/TC01_CRDCDH-502-AssignDataCommonsPersonnel

Admin on Manage Users. Never Save. Does not cover DCP DS-activity email (CRDCDH-1810).

Flow:
  1. Edit pbac.Dcp-automation. Data Commons present, visible, enabled, required asterisk,
     at least 2 options. Escape to close. Cancel.
  2. Edit pbac.Submitter-automation. Cycle Role to User, Submitter, Federal Lead, Admin —
     Data Commons stays hidden. Switch Role to Data Commons Personnel — the field appears.
     Cancel.
"""

from __future__ import annotations

import logging

import pytest

from crdc_pw.hub import Hub
from crdc_pw.pages.users import ROLE_DISPLAY, ManageUsersPage

log = logging.getLogger("crdc_pw.tc502_pbac")

pytestmark = [pytest.mark.CRDC_PBAC, pytest.mark.CRDC_Regression]

_HIDDEN_MS = 3_000


@pytest.mark.parametrize("hub", ["Admin"], indirect=True)
def test_TC01_CRDCDH_502_AssignDataCommonsPersonnel(hub: Hub) -> None:
    users = ManageUsersPage(hub)
    users.open()

    # 1. Edit Dcp: Data Commons present, enabled, asterisk, multi-select
    users.find_and_edit("Dcp")
    try:
        present = users.data_commons_present()
        assert present, "Edit Dcp: Data Commons present: expected displayed"
        assert users.data_commons_enabled(), "Edit Dcp: Data Commons enabled: expected enabled, got Mui-disabled"
        assert users.data_commons_asterisk_visible(), "Edit Dcp: Data Commons required asterisk not visible"
        names = users.read_data_commons_option_labels()
        assert len(names) >= 2, (
            f"Edit Dcp: Data Commons multi-select options: expected at least 2, got {len(names)}: {names}"
        )
        log.info("Dcp Data Commons options (%s): %s", len(names), names)
    finally:
        users.cancel_without_saving()

    # 2. Edit Submitter: field hidden except when Role is Data Commons Personnel
    users.find_and_edit("Submitter")
    try:
        for role_key, role_display in ROLE_DISPLAY.items():
            if role_key == "Dcp":
                continue
            users.select_role(role_key)
            hidden = not users.data_commons_present(timeout_ms=_HIDDEN_MS)
            assert hidden, (
                f"Edit Submitter Role={role_display}: Data Commons hidden: "
                "expected not present but was displayed"
            )
            log.info("Submitter Role=%s: Data Commons hidden", role_display)

        users.select_role("Dcp")
        shown = users.data_commons_present()
        assert shown, (
            "Edit Submitter after Role=Data Commons Personnel: Data Commons appears: "
            "expected displayed but was not present"
        )
        log.info("Submitter Role=Data Commons Personnel: Data Commons appears")
    finally:
        users.cancel_without_saving()

    log.info("PASS CRDCDH-502: Assign Data Commons Personnel field checks")
