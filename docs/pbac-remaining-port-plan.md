# PBAC remainder — port plan

Katalon suite `Test Suites/CRDC_PBAC.ts` still has two linked cases that are not in Playwright. TC01–TC17 and `EnableAllPermissions` are already ported (`tests/Pbac/`, `tests/SuiteSetup/`).

This is the planning list for those four. Delete or shrink this file when they land.

**Not in this plan:** `CRDC_EmailNotifications` (Gmail / BCC). CRDCDH-502 explicitly does not cover DCP DS-activity email (CRDCDH-1810).

## Status

| Katalon case | `isRun` | PW today | Mongo | Suggested wave |
|---|---|---|---|---|
| `TC16_CRDC-PbacManageScope-Admin` | true | **Done** — `tests/Pbac/test_TC16_CRDC-PbacManageScope-Admin.py` | **Yes** — `count` vs UI totals | 1 |
| `TC17_CRDC-PbacManageScope-Fedlead` | true | **Done** — `tests/Pbac/test_TC17_CRDC-PbacManageScope-Fedlead.py` | **Yes** — Users with `role: Federal Lead` | 1 |
| `CRDCDH-502` Assign Data Commons Personnel | true | missing | No | 2 |
| `CRDCDH-2175` Request Access Studies / Institution | true | missing | No | 2 |

Marker: `CRDC_PBAC` (and `CRDC_Regression` if siblings use it). Serial; no `-n`. `conftest.py` already forces EnableAll last when collected.

Suggested files for Wave 2 (names keep `-k 502` / `-k 2175` working):

- `tests/Pbac/test_TC01_CRDCDH-502_AssignDataCommonsPersonnel.py`
- `tests/Pbac/test_TC01_CRDCDH-2175_RequestAccessStudiesInstitution.py`

## Shared rules (same as existing PBAC)

- Tests own pass/fail (`assert` / `expect`). Pages click and read. Utils are oracles (Mongo `count`, not `verifyTableCountMatchesMongoCollection`).
- No ValidationReport.
- Do not commit Mongo URI, PEM, or passwords.
- Full `pytest -m CRDC_PBAC` must still end with EnableAll. After negatives, Fedlead/Dcp/Submitter/User optional boxes stay unchecked unless a later case restores them (TC17 already restores Fedlead positive before the Fedlead login).

---

## Wave 1 — Manage scope vs DocumentDB (TC16, TC17) — Done

`Mongo.count(collection, filter=None)` is on [`src/crdc_pw/utils/mongo.py`](../src/crdc_pw/utils/mongo.py). Tests assert `ui_total == mongo.count(...)`. Skip with `skip_if_mongo_unset` **before** permission edits so CI / no-VPN Auxiliary-style PBAC runs stay green.

Katalon: `DatabaseUtils.verifyTableCountMatchesMongoCollection` (connect, `countDocuments`, close). Collection names are Hub DocumentDB, not SQL.

### TC16 Admin

Katalon: [`Scripts/CRDC/Pbac/TC16_CRDC-PbacManageScope-Admin`](../../crdc-dh-automation/Scripts/CRDC/Pbac/TC16_CRDC-PbacManageScope-Admin/Script1773072346595.groovy)

1. Admin. Manage Users. `editPbacPermissions('Admin', 'positive')` — reuse `ManageUsersPage.apply_positive_permission_edit('Admin')` (or `pbac_helpers` if that already wraps Excel write; TC16 does not need the Excel expected sheet for the Mongo step).
2. Manage Studies: filter **Status = All** (default is Active; `approvedStudies` includes Inactive). `table_total()` vs `count("approvedStudies")`.
3. Manage Programs: UI total vs `count("organization", {"status": "Active"})`.
4. Manage Institutions: UI total vs `count("institutions", {"status": "Active"})`.
5. Manage Users: UI total vs `count("users")`.

PW gaps:

- Studies: [`StudiesListPage.table_total()`](../src/crdc_pw/pages/studies.py) and `apply_filters(status="All")` already exist.
- Programs: [`ProgramsListPage`](../src/crdc_pw/pages/programs.py) has filters/open; **no `table_total()`** — add via `BasePage.read_displayed_rows()` like studies.
- Institutions: header locator exists (`ManageInstitutions-Link`); **no `open_manage_institutions()`** and **no list page**. Locators: `locators/CRDC/AILocators/Institutions/List/` (container + Add only). Need a thin `InstitutionsListPage` (`open`, optional Active filter, `table_total`).
- Users: [`ManageUsersPage`](../src/crdc_pw/pages/users.py) has open/find/edit; **no `table_total()`**.

### TC17 Fedlead

Katalon: [`Scripts/CRDC/Pbac/TC17_CRDC-PbacManageScope-Fedlead`](../../crdc-dh-automation/Scripts/CRDC/Pbac/TC17_CRDC-PbacManageScope-Fedlead/Script1773072367908.groovy)

1. Admin. Manage Users. `editPbacPermissions('Fedlead', 'positive')`.
2. `auth.switch_user(hub, "Fedlead")` (do not close the browser like Katalon).
3. Manage Users. UI total vs `count("users", {"role": "Federal Lead"})`.

Same `table_total` on Manage Users as TC16. Mongo role string is the Hub value `"Federal Lead"`, not `Fedlead`.

### Live verify

Needs `MongoUri` / `MongoDatabase` in gitignored yaml (same as TC11) and DocumentDB reachability. If unset, skip both tests; rest of `CRDC_PBAC` still runs.

```bash
env -u PLAYWRIGHT_BROWSERS_PATH .venv/bin/python -m pytest tests/Pbac/test_TC16_CRDC-PbacManageScope-Admin.py tests/Pbac/test_TC17_CRDC-PbacManageScope-Fedlead.py --headed
```

---

## Wave 2 — Field / dialog cases (no Mongo)

### CRDCDH-502 Assign DCP

Katalon: script + `Pbac.verifyDCPFields` / `assertDataCommonsFieldVisible` in [`Keywords/utilities/Pbac.groovy`](../../crdc-dh-automation/Keywords/utilities/Pbac.groovy).

Admin, Manage Users, **never Save**:

1. Edit `pbac.Dcp-automation`. Data Commons dropdown: present, visible, not `Mui-disabled`, required asterisk, **≥ 2** options. Escape to close. Cancel.
2. Edit `pbac.Submitter-automation`. Cycle Role to User, Submitter, Federal Lead, Admin — Data Commons **hidden**. Switch Role to Data Commons Personnel — field **appears**. Cancel.

Reuse `ManageUsersPage.find_and_edit` and `ROLE_DISPLAY` (`Dcp` → `Data Commons Personnel`). Add Cancel-without-save (Katalon `cancelEditUserWithoutSaving`). Locator already in YAML: `CRDC/AILocators/Users/Profile/DataCommons-Ddn` (and asterisk / options if missing — add under that folder, do not invent XPath in the test).

Keep checks on the page or in the test; do not grow `pbac_helpers` unless both 502 and another case share the same sequence.

### CRDCDH-2175 Request Access

Katalon: `Pbac.verifyRequestAccessFields`. Submitter, User Profile, **never Submit** (Cancel in `finally`).

1. Hover Request Access — tooltip `Request role change, study access, or institution update.`
2. Open dialog.
3. Studies present + required asterisk. Institution present + required asterisk. **Organization absent**.
4. Empty Submit — Institution and Studies helpers `This field is required`; dialog stays open.
5. Studies list: ≥ 2 options; each label is `Abbr - Full Name` or a single name (sort not asserted).
6. Institution list: ≥ 2 options, **ascending**.
7. Type a unique name not in the list; the input keeps that value.
8. Cancel.

PW:

- [`UserProfilePage.is_request_access_button_visible`](../src/crdc_pw/pages/users.py) exists; no dialog helper yet.
- [`locators/CRDC/AILocators/AccessRequest/AccessRequest.yaml`](../locators/CRDC/AILocators/AccessRequest/AccessRequest.yaml) has dialog / Studies / Institution / Submit / Cancel. Katalon also uses asterisks, errors, option lists, Organization field, Studies menu backdrop — add those locators if Hub still has `data-testid`s.
- Tooltip: same pattern as studies export (`verify_tooltip_on_hover` / page method).
- A small `AccessRequestDialog` on the profile page (or a dedicated page object) is justified: it is a different screen from the permission form.

Standalone after negatives: Submitter optional boxes may be unchecked (TC14). Request Access is on Profile, not the PBAC checkbox grid; still confirm live that the button shows for Submitter after a negative run. If it disappears, run 2175 after EnableAll or restore Submitter positive in the test.

---

## Out of scope

- Notification email keys already skipped in TC06–TC15.
- CLI `dataRecords` Mongo counts (not PBAC).
- Data Explorer vs Mongo (CRDCDH-3026 TC202).
- GraphQL / API.

## After both waves

- README / onboarding: PBAC is TC01–TC17 + 502 + 2175 + EnableAll; drop “manage-scope deferred”.
- `pytest --collect-only -q -m CRDC_PBAC` should list the four new modules plus existing ones.
- Delete this file (same as the Auxiliary port plan).
