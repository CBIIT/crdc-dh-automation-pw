"""Katalon: Test Cases/CRDC/Pbac/TC16_CRDC-PbacManageScope-Admin

Admin enables own optional permissions, then compares Manage Studies / Programs /
Institutions / Users table totals to DocumentDB collection counts.

Skipped when MongoUri / MongoDatabase are empty so the rest of PBAC still runs.
If they are set, a connection or count mismatch is a failure.

Assert UI == Mongo.count here, not a mongo.py verify_*. Katalon
verifyTableCountMatchesMongoCollection was connect + countDocuments + close;
later ports need the same count primitive with different collections/filters.

Flow:
  1. Admin: enable optional Admin permissions
  2. Manage Studies Status=All vs approvedStudies (default UI is Active; Mongo includes Inactive)
  3. Manage Programs vs organization {status: Active}
  4. Manage Institutions vs institutions {status: Active}
  5. Manage Users vs users
"""

from __future__ import annotations

import logging

import pytest

from crdc_pw.hub import Hub
from crdc_pw.pages.institutions import InstitutionsListPage
from crdc_pw.pages.programs import ProgramsListPage
from crdc_pw.pages.studies import StudiesListPage
from crdc_pw.pages.users import ManageUsersPage
from crdc_pw.utils.mongo import Mongo, skip_if_mongo_unset
from crdc_pw.utils.pbac_helpers import edit_pbac_permissions

log = logging.getLogger("crdc_pw.tc16_pbac")

pytestmark = [pytest.mark.CRDC_PBAC, pytest.mark.CRDC_Regression]


@pytest.mark.parametrize("hub", ["Admin"], indirect=True)
def test_TC16_CRDC_PbacManageScope_Admin(hub: Hub) -> None:
    skip_if_mongo_unset(hub.settings)  # skip before a permission edit

    # 1. Admin enables own optional permissions
    edit_pbac_permissions(hub, "Admin", "positive")

    studies = StudiesListPage(hub)
    programs = ProgramsListPage(hub)
    institutions = InstitutionsListPage(hub)
    users = ManageUsersPage(hub)

    with Mongo(hub.settings) as mongo:
        # 2. Manage Studies: Status All vs approvedStudies (no filter)
        studies.open()
        studies.apply_filters(status="All")
        ui_studies = studies.table_total()
        mongo_studies = mongo.count("approvedStudies")
        log.info("Studies UI=%s Mongo approvedStudies=%s", ui_studies, mongo_studies)
        assert ui_studies == mongo_studies, (
            f"Manage Studies total {ui_studies} != approvedStudies count {mongo_studies}"
        )

        # 3. Manage Programs vs organization Active
        programs.open()
        ui_programs = programs.table_total()
        mongo_programs = mongo.count("organization", {"status": "Active"})
        log.info("Programs UI=%s Mongo organization Active=%s", ui_programs, mongo_programs)
        assert ui_programs == mongo_programs, (
            f"Manage Programs total {ui_programs} != organization Active count {mongo_programs}"
        )

        # 4. Manage Institutions vs institutions Active
        institutions.open()
        ui_institutions = institutions.table_total()
        mongo_institutions = mongo.count("institutions", {"status": "Active"})
        log.info(
            "Institutions UI=%s Mongo institutions Active=%s",
            ui_institutions,
            mongo_institutions,
        )
        assert ui_institutions == mongo_institutions, (
            f"Manage Institutions total {ui_institutions} != institutions Active count {mongo_institutions}"
        )

        # 5. Manage Users vs users (no filter)
        users.open()
        ui_users = users.table_total()
        mongo_users = mongo.count("users")
        log.info("Users UI=%s Mongo users=%s", ui_users, mongo_users)
        assert ui_users == mongo_users, (
            f"Manage Users total {ui_users} != users count {mongo_users}"
        )

    log.info("PASS TC16: Admin manage-scope totals match DocumentDB")
