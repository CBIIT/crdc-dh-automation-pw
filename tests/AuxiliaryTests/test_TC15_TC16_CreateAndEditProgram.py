"""Katalon: TC15_CreateNewProgram and TC16_EditExistingProgram

`hub` is already signed in as Admin (fixture). This file is the scenario after login.

Katalon TC15 calls addNewProgram(); TC16 edits a hardcoded AutoProgram-TC15-10 (run TC15 first).
This port is one test: timestamped create, then edit the same program and read fields back.
Duplicate name is a failure. Each run leaves a program in Manage Programs. No cleanup.

Flow:
  1. Open Manage Programs
  2. Add Program with timestamped name and abbreviation; Save; success snackbar is required
  3. Filter the list by that name and assert exactly one row
  4. Edit abbreviation, description, and status Active; Save
  5. Reopen Edit and assert those fields on the form
"""

from __future__ import annotations

import logging
from datetime import datetime

import pytest
from playwright.sync_api import expect

from crdc_pw.hub import Hub
from crdc_pw.pages.program_form import ProgramFormPage
from crdc_pw.pages.programs import ProgramsListPage

log = logging.getLogger("crdc_pw.tc15_tc16")

pytestmark = [pytest.mark.CRDC_Auxiliary, pytest.mark.CRDC_Parallel]

def test_TC15_TC16_CreateAndEditProgram(hub: Hub) -> None:
    programs = ProgramsListPage(hub)
    form = ProgramFormPage(hub)
    ts = datetime.now().strftime("%Y%m%d-%H%M%S")
    name = f"autoQA-Program-{ts}"
    abbreviation = f"autoQA-{ts}"
    edited_abbreviation = f"autoQA-ed-{ts}"
    edited_description = f"updated description {ts}"

    # 1. User menu → Manage Programs
    programs.open()
    expect(programs.container).to_be_visible()
    expect(programs.add_program).to_be_visible()

    # 2. Add Program (TC15): timestamped name / abbreviation, Save, success snackbar
    programs.click_add()
    form.wait_until_ready()
    form.fill(name=name, abbreviation=abbreviation, skip_status=True)
    form.save()
    form.assert_created()
    programs.wait_until_ready()

    # 3. Filter by the new name: exactly one row, and it contains that name
    programs.apply_filters(program_name=name)
    rows = programs.read_table_rows()
    assert len(rows) == 1, f"expected 1 Manage Programs row for {name!r}, got {len(rows)}"
    found = any(name in (cell or "") for cell in rows[0])
    assert found, f"row after filter does not contain {name!r}: {rows[0]}"

    # 4. Edit the same program (TC16): abbreviation, description, status Active, Save
    programs.edit_row(name)
    form.wait_until_ready()
    form.fill(
        abbreviation=edited_abbreviation,
        description=edited_description,
        status="Active",
        only_provided=True,
    )
    form.save()
    programs.wait_until_ready()

    # 5. Reopen Edit and read the form back (Hub stores abbreviation in uppercase)
    programs.edit_row(name)
    form.wait_until_ready()
    fields = form.read_fields()
    form.cancel()
    programs.wait_until_ready()

    problems: list[str] = []
    if fields["abbreviation"].casefold() != edited_abbreviation.casefold():
        problems.append(f"abbreviation {fields['abbreviation']!r} != {edited_abbreviation!r}")
    if fields["description"] != edited_description:
        problems.append(f"description {fields['description']!r} != {edited_description!r}")
    if "Active" not in fields["status"]:
        problems.append(f"status {fields['status']!r} does not contain Active")
    assert not problems, "Program edit read-back: " + "; ".join(problems)
    log.info("PASS TC15/TC16: created and edited program %s as %s", name, hub.role)
