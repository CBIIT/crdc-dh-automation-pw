"""Katalon: Test Cases/CRDC/Pbac/TC17_CRDC-PbacManageScope-Fedlead

Admin enables Fedlead optional permissions, then Fedlead compares Manage Users
table total to DocumentDB users with role Federal Lead.

Skipped when MongoUri / MongoDatabase are empty so the rest of PBAC still runs.
If they are set, a connection or count mismatch is a failure.

Assert UI == Mongo.count here, not a mongo.py verify_*. Katalon
verifyTableCountMatchesMongoCollection was connect + countDocuments + close.

Flow:
  1. Admin: enable optional Fedlead permissions
  2. Switch to Fedlead
  3. Manage Users vs users {role: Federal Lead}
"""

from __future__ import annotations

import logging

import pytest

from crdc_pw.auth import switch_user
from crdc_pw.hub import Hub
from crdc_pw.pages.users import ManageUsersPage
from crdc_pw.utils.mongo import Mongo, skip_if_mongo_unset
from crdc_pw.utils.pbac_helpers import edit_pbac_permissions

log = logging.getLogger("crdc_pw.tc17_pbac")

pytestmark = [pytest.mark.CRDC_PBAC, pytest.mark.CRDC_Regression]


@pytest.mark.parametrize("hub", ["Admin"], indirect=True)
def test_TC17_CRDC_PbacManageScope_Fedlead(hub: Hub) -> None:
    skip_if_mongo_unset(hub.settings)  # skip before a permission edit

    # 1. Admin enables optional Fedlead permissions
    edit_pbac_permissions(hub, "Fedlead", "positive")

    # 2. Same browser: Fedlead session (Katalon logged out and back in)
    switch_user(hub, "Fedlead")

    users = ManageUsersPage(hub)

    with Mongo(hub.settings) as mongo:
        # 3. Manage Users vs users with Hub role string Federal Lead
        users.open()
        ui_users = users.table_total()
        mongo_users = mongo.count("users", {"role": "Federal Lead"})
        log.info("Users UI=%s Mongo users Federal Lead=%s", ui_users, mongo_users)
        assert ui_users == mongo_users, (
            f"Manage Users total {ui_users} != users Federal Lead count {mongo_users}"
        )

    log.info("PASS TC17: Fedlead manage-scope Users total matches DocumentDB")
