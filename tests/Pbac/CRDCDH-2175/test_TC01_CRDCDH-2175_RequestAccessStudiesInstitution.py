"""Katalon: Test Cases/CRDC/Pbac/CRDCDH-2175/TC01_CRDCDH-2175-RequestAccessStudiesInstitution

Submitter on User Profile. Never Submit (Cancel in finally).

Flow:
  1. Hover Request Access — tooltip
  2. Open the Request Access dialog
  3. Studies present with required asterisk
  4. Institution present with required asterisk
  5. Organization field not present
  6. Empty Submit — Institution and Studies helpers "This field is required"; dialog stays open
  7. Studies list: at least 2 options; labels are "Abbr - Full Name" or name only (sort not asserted)
  8. Institution list: at least 2 options, sorted ascending
  9. Type a unique name that is not in the list; the typed value is kept
  10. Cancel
"""

from __future__ import annotations

import logging
import time

import pytest

from crdc_pw.hub import Hub
from crdc_pw.pages.access_request import AccessRequestDialog
from crdc_pw.pages.users import UserProfilePage

log = logging.getLogger("crdc_pw.tc2175_pbac")

pytestmark = [pytest.mark.CRDC_PBAC, pytest.mark.CRDC_Regression]


def _study_format_ok(names: list[str]) -> bool:
    for name in names:
        if " - " not in name:
            continue
        left, right = name.split(" - ", 1)
        if not left or not right:
            return False
    return True


@pytest.mark.parametrize("hub", ["Submitter"], indirect=True)
def test_TC01_CRDCDH_2175_RequestAccessStudiesInstitution(hub: Hub) -> None:
    profile = UserProfilePage(hub)
    dialog = AccessRequestDialog(hub)

    # 1. Profile (Submitter has no PBAC panels)
    profile.open_profile_menu_only()

    # 2. Hover Request Access tooltip
    dialog.assert_tooltip()

    dialog.open()
    try:
        # 3–5. Studies / Institution required; Organization absent
        assert dialog.studies_present(), "Studies present: expected displayed"
        assert dialog.studies_asterisk_visible(), "Studies required asterisk not visible"
        assert dialog.institution_present(), "Institution present: expected displayed"
        assert dialog.institution_asterisk_visible(), "Institution required asterisk not visible"
        assert not dialog.organization_present(), (
            "Organization field removed: expected not present but was displayed"
        )

        # 6. Empty Submit — required helpers; dialog stays open
        dialog.click_submit()
        inst_error = dialog.institution_error_text()
        studies_error = dialog.studies_error_text()
        assert inst_error == "This field is required", (
            f"Institution required helper: expected 'This field is required' but was {inst_error!r}"
        )
        assert studies_error == "This field is required", (
            f"Studies required helper: expected 'This field is required' but was {studies_error!r}"
        )
        assert dialog.is_dialog_open(), "Dialog still open after empty Submit: expected displayed"

        # 7. Studies options
        study_names = dialog.read_study_option_labels()
        assert len(study_names) >= 2, (
            f"Studies multi-select options: expected at least 2, got {len(study_names)}"
        )
        assert _study_format_ok(study_names), f"Studies option format: bad labels: {study_names}"
        log.info("Studies options (%s): %s", len(study_names), study_names)
        dialog.close_studies_menu()

        # 8. Institution options, ascending
        inst_names = dialog.read_institution_option_labels()
        assert len(inst_names) >= 2, (
            f"Institution options: expected at least 2, got {len(inst_names)}"
        )
        inst_lower = [name.lower() for name in inst_names]
        assert inst_lower == sorted(inst_lower), f"Institution sorted: expected ascending, order: {inst_names}"
        log.info("Institution options (%s): %s", len(inst_names), inst_names)

        # 9. Type-in when not in the list
        fake = f"CRDCDH2175-no-inst-{int(time.time() * 1000)}"
        typed = dialog.type_institution(fake)
        assert typed == fake, (
            f"Institution type-in when not in list: expected {fake!r} but was {typed!r}"
        )
    finally:
        dialog.cancel()

    log.info("PASS CRDCDH-2175: Request Access Studies / Institution field checks")
