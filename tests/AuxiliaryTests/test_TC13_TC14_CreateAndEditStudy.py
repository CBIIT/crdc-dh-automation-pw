"""Katalon: TC13_CreateNewStudy and TC14_EditExistingStudy

`hub` is already signed in as Admin (fixture). This file is the scenario after login.

Katalon TC13 calls addNewStudy(); TC14 edits a hardcoded AutoStudy-TC13-6 (run TC13 first).
This port is one test: timestamped create under auto_program, then edit acronym / program
AutoTest-Program / access Open, assert the list row, and read the form back.

AutoTest-Program is the same unique program TC08 already uses. Katalon's Not Applicable is
two dropdown rows on QA (empty choice vs a named org) and does not round-trip.

Needs auto_program (create) and AutoTest-Program (edit) on the profile. Each run leaves a
study in Manage Studies. No cleanup.

Flow:
  1. Open Manage Studies
  2. Add Study with timestamped name under auto_program; Save
  3. Filter by that name and assert name, acronym, and auto_program on the row
  4. Edit acronym, program AutoTest-Program, access Open; Save
  5. Assert those values on the list row
  6. Reopen Edit and assert those fields on the form
"""

from __future__ import annotations

import logging
from datetime import datetime

import pytest
from playwright.sync_api import expect

from crdc_pw.hub import Hub
from crdc_pw.pages.studies import StudiesListPage
from crdc_pw.pages.study_form import StudyFormPage

log = logging.getLogger("crdc_pw.tc13_tc14")

pytestmark = [pytest.mark.CRDC_Auxiliary, pytest.mark.CRDC_Parallel]

AUTO_PROGRAM = "auto_program"
AUTO_GPA = "Auto-GPA"
AUTO_DBGAP = "phs000001"
EDIT_PROGRAM = "AutoTest-Program"


def test_TC13_TC14_CreateAndEditStudy(hub: Hub) -> None:
    studies = StudiesListPage(hub)
    form = StudyFormPage(hub)
    ts = datetime.now().strftime("%Y%m%d-%H%M%S")
    name = f"autoQA-Study-{ts}"
    acronym = f"autoQA-{ts}"
    edited_acronym = f"autoQA-ed-{ts}"

    # 1. User menu → Manage Studies
    studies.open()
    expect(studies.container).to_be_visible()
    expect(studies.add_study).to_be_visible()

    # 2. Add Study (TC13): timestamped name, auto_program, Open, Save
    studies.click_add()
    form.wait_until_ready()
    form.fill(
        name=name,
        acronym=acronym,
        gpa=AUTO_GPA,
        program=AUTO_PROGRAM,
        access_types="Open",
        dbgap=AUTO_DBGAP,
    )
    form.save()
    studies.wait_until_ready()

    # 3. Filter by the new name: row shows name, acronym, and auto_program
    studies.apply_filters(study_name=name)
    rows = studies.read_table_rows()
    assert len(rows) >= 1, f"expected at least 1 Manage Studies row for {name!r}, got {len(rows)}"
    created = rows[0]
    missing = [
        label
        for label, value in (("name", name), ("acronym", acronym), ("program", AUTO_PROGRAM))
        if value not in " ".join(created)
    ]
    assert not missing, f"row after create missing {missing}: {created}"

    # 4. Edit the same study (TC14): acronym, AutoTest-Program, Open, Save
    studies.edit_row(name)
    form.wait_until_ready()
    form.fill(
        acronym=edited_acronym,
        program=EDIT_PROGRAM,
        access_types="Open Access",
        only_provided=True,
    )
    form.save()
    studies.wait_until_ready()

    # 5. Filter again: list row has the edited acronym, AutoTest-Program, and Open
    studies.apply_filters(study_name=name)
    rows = studies.read_table_rows()
    assert len(rows) >= 1, f"expected at least 1 Manage Studies row for {name!r}, got {len(rows)}"
    row = rows[0]
    blob = " ".join(row)
    problems: list[str] = []
    if edited_acronym not in blob:
        problems.append(f"acronym {edited_acronym!r} not in row {row}")
    if EDIT_PROGRAM not in blob:
        problems.append(f"program {EDIT_PROGRAM!r} not in row {row}")
    if "Open" not in blob:
        problems.append(f"access Open not in row {row}")

    # 6. Reopen Edit and read the form back
    studies.edit_row(name)
    form.wait_until_ready()
    fields = form.read_fields()
    form.cancel()
    studies.wait_until_ready()
    if edited_acronym.casefold() not in fields["acronym"].casefold():
        problems.append(f"form acronym {fields['acronym']!r} != {edited_acronym!r}")
    if EDIT_PROGRAM not in fields["program"]:
        problems.append(f"form program {fields['program']!r} does not contain {EDIT_PROGRAM!r}")
    if fields["open"] != "true":
        problems.append(f"form open access {fields['open']!r}")
    assert not problems, "Study edit read-back: " + "; ".join(problems)
    log.info("PASS TC13/TC14: created and edited study %s as %s", name, hub.role)
