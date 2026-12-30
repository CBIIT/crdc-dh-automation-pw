# QA onboarding — CRDC Data Hub Playwright tests

This is the starting point if you are new to **`crdc-dh-automation-pw`**. It covers what this repo is, how it works today, how to set it up and run tests, and what “done” looks like after we leave Katalon.

You do **not** need Katalon Studio installed to run this project. You do need a Hub QA account (or the shared automation accounts) and Python 3.11+.

---

## What this project is

CRDC Data Hub UI automation used to live in **`crdc-dh-automation`**: Katalon Studio, Groovy, Selenium. This repo is the replacement: **Python + pytest + Playwright**.

It is a **behavior-preserving port**, not a rewrite of the product under test:

- Same Hub environments (Dev, QA, QA2)
- Same Login.gov accounts and roles
- Same test intent, case IDs (`TC##_CRDCDH-…`), and input files (TSV, plus Excel where a sheet drives a suite) as we bring suites over
- New engine, locators stored as YAML, tests written as pytest

The sibling Katalon project is still the live suite for areas not yet ported; Smoke is ported and audited, and the rest cut over area by area. Do not freeze Katalon globally; a suite moves here when that slice is green.

---

## Where we are vs the end goal

### Today

The framework can:

- Load Hub URL and Login.gov credentials from one YAML file per environment
- Look up locators the same way Katalon did (`CRDC/Login/...`)
- Sign in through Login.gov with TOTP (one-time password)
- Reuse a saved browser session so the next run does not pay OTP every time
- Sign in as **Admin, Fedlead, Dcp, Submitter, User, and Master** and land on Hub (TC18)
- Run the live suites below, using the same suite markers as Katalon. Full list of cases per suite: [suite-catalog.md](suite-catalog.md)

| Area | Marker(s) | Ported |
|---|---|---|
| Smoke | `CRDC_Smoke` | All 20 cases linked in Katalon `CRDC_Smoke.ts`, audited against Katalon |
| Auxiliary | `CRDC_Auxiliary` | 13 of 13 runnable Katalon cases (TC15/TC16 and TC13/TC14 are combined create-then-edit), plus PW-only Release Notes (CRDCDH-4006), six-role login (TC18) and SDM (CRDCDH-4027). TC11 creates a Data Submission then queries DocumentDB (`submissions`); it skips when `MongoUri` is empty |
| PBAC | `CRDC_PBAC` | TC01-TC05 defaults, TC06-TC10 positives, TC11-TC15 negatives, TC16–TC17 manage-scope vs DocumentDB (skip if `MongoUri` empty), CRDCDH-502, CRDCDH-2175, then EnableAllPermissions |
| Data Submissions | `CRDC_DSFlow`, `CRDC_DataFileUpload` | 14 of 15 DSFlow cases collected and 15 Data File Upload cases under `tests/DataSubmissions/GC/`. DSFlow TC14 and TC18 use the upload CLI; TC202 requires MongoDB. |
| Data validation | `CRDC_DataValidation_Excel` | 15 GC / ICDC / CTDC cases defined as TSV under `tests/DataValidation/` |
| CTDC | `CRDC_CTDCSuite` | Partial: 699 TC101, TC103, PW-only TC104 (`pytest -m CRDC_CTDCSuite`) |
| Submission Requests | `CRDC_SubmissionRequests` | CRDCDH-332 TC01, CRDCDH-3948 TC01-TC04, CRDCDH-3952 TC01 |

Not here yet: notification emails, GraphQL/API cases, and the remaining Data Submissions and Submission Request cases. `pytest --collect-only -q -m <marker>` shows exactly what a marker selects.

### End goal (after the port)

Replace the Katalon Hub suites with this repo so QA and CI run Playwright instead of Katalon:

| Area (Katalon today) | Rough size | Lands in this repo as |
|---|---:|---|
| Data Submissions | ~79 cases | `tests/` + DS page objects (largest slice) |
| Notification emails | ~27 | UI in Playwright; existing Gmail Python stays |
| Submission Requests | ~19 | SR form + list |
| PBAC | ~19 | First real suite after login |
| Admin / lists / aux | ~16 | Programs, Studies, institutions, dashboard |
| API | ~3 | GraphQL via HTTP, not the browser |

**Cutover rule:** dual-run a suite on QA until it matches Katalon, then retire that Katalon suite. Not a big-bang switch.

Where the remaining work stands:

1. **Done:** login and session reuse, shared UI helpers on `BasePage` (tables, MUI dropdowns, snackbars), PBAC TC01-TC17 plus CRDCDH-502 and CRDCDH-2175, the Smoke suite, the Auxiliary suite (13 of 13 runnable Katalon cases, including TC11 Mongo), TSV-driven data validation, Data File Upload (15 cases on the marker), the upload CLI, and CI on GitHub Actions (manual trigger)
2. **Next:** DSFlow remainder, then Submission Requests — see [dev/katalon-suite-port-status.md](dev/katalon-suite-port-status.md)
3. **Non-browser oracles:** GraphQL, Gmail; Mongo is in `utils/mongo.py` (Auxiliary TC11 `find_one`, PBAC TC16/TC17 `count`, CLI `dataRecords` via `count_data_records`). Remaining Mongo: Data Explorer
4. **Notifications and remaining admin**
5. **CI on every PR and on a schedule;** Katalon retired suite by suite

If you are joining during the port, expect new tests to show up as pytest files that still mention the Katalon case name in a comment.

---

## How the framework is laid out

Every live Hub test uses the same pattern:

1. **Fixture** (`hub`) — open the browser, sign in as a role (Login.gov / saved cookies). Same idea as Katalon `closeBrowser` + `loginToCrdcOtp` at the top of every script, except it is not copied into each pytest file.
2. **Page** — one Hub screen. Locators stay in YAML; the page turns those paths into clicks, fills, and reads.
3. **Test** — the *scenario* plus asserts: construct the page, drive it, `expect` / `assert` in the pytest file.
4. **Utils** (optional) — Excel, GitHub raw, TOTP when the case is not page-only. Not a screen.

Initial login is **setup**, not a line in the test. **TC08** (Manage Studies list and filter) is the example below: construct a page, navigate, `expect`, filter, assert. PBAC and DS tests follow the same pattern after the same logged-in `hub`.

If login or the browser fails, follow the plumbing table below. If you want to know *what the case is testing*, read the pytest file.

### Core pieces

These files are the whole framework. Everything else is a page or a test that uses them.

```mermaid
flowchart TB
  pytestRun[pytest]
  conftest[conftest.py]
  configPy[config.py]
  configYaml[config/qa.yaml]
  loader[LocatorLoader]
  locYaml[locators YAML]
  authPy[auth.py]
  hubBag[Hub]
  testFile[test file]
  pageObj[pages]
  utilsBox[utils]
  pytestRun --> conftest
  conftest --> configPy
  configPy --> configYaml
  conftest --> loader
  loader --> locYaml
  conftest --> authPy
  authPy --> hubBag
  conftest --> hubBag
  hubBag --> testFile
  testFile --> pageObj
  pageObj --> loader
  testFile -.-> utilsBox
```

| Piece | File | Job in one sentence |
|---|---|---|
| **pytest** | you run this | Discovers tests and asks `conftest` for fixtures |
| **conftest** | `tests/conftest.py` | Setup for every live test: open browser, log in, HTML report, failure screenshot. Not a page. |
| **config** | `src/crdc_pw/config.py` + `config/qa.yaml` | Which Hub URL and which Login.gov accounts (was Katalon Profiles) |
| **locators** | `locators/CRDC/**/*.yaml` + `src/crdc_pw/locators/loader.py` | Katalon path → XPath (was Object Repository) |
| **auth** | `src/crdc_pw/auth.py` | Login.gov OTP / Grant, file-locked `storage_state`. Fixture only. Tests do not call this unless the *scenario* switches user |
| **hub** | `src/crdc_pw/hub.py` | Thin bag the fixture hands the test: this tab, this role, locators, settings. Not the Hub website |
| **pages** | `src/crdc_pw/pages/` | One Hub screen each (`StudiesListPage`, `HeaderPage`, …). Clicks and reads. `BasePage` holds locator resolve, Hub timeouts, and shared table / dropdown / snackbar helpers |
| **tests** | `tests/AuxiliaryTests/`, `tests/Pbac/`, `tests/SuiteSetup/`, `tests/DataSubmissions/`, `tests/DataValidation/` | Scenario + pass/fail. Same Katalon suite names (`CRDC_Auxiliary`, `CRDC_PBAC`, `CRDC_Smoke`, `CRDC_DataValidation`) |
| **utils** | `src/crdc_pw/utils/` | Optional oracles (Excel, TOTP, GitHub raw, Mongo). Not a screen |

How one live test runs:

```mermaid
sequenceDiagram
  participant P as pytest
  participant C as conftest
  participant A as auth
  participant T as test
  participant PG as page
  P->>C: this test asked for hub
  C->>C: load qa.yaml and YAML locators
  C->>A: ensure_storage_state then land on Hub
  A-->>C: signed in on this tab
  C->>T: here is hub
  T->>PG: open filter read
  PG-->>T: rows or text
  T->>T: expect or assert
```

Adding TC12 does **not** mean editing conftest, hub, auth, or config. You add a page (if the screen is new) and a pytest file. Touch auth/conftest only when login or session setup is wrong.

### Layers (test author's view)

The files above collapse to four jobs when you write a case:

```mermaid
flowchart LR
  fixture["conftest builds hub"]
  test["test: scenario + asserts"]
  page["pages/"]
  yaml["locators YAML"]
  utils["utils/"]
  fixture --> test
  test --> page
  page --> yaml
  test -.-> utils
```

`hub` is who is signed in. The **test** owns the scenario and asserts. A **page** is one Hub screen. **utils** is optional: Excel, GitHub raw markdown, TOTP — not a screen.

### Folders

```
crdc-dh-automation-pw/
├── tests/                  # pytest files (Katalon Test Case / Script)
│   ├── conftest.py         # builds `hub`: browser + login  ← start here if login fails
│   ├── AuxiliaryTests/     # numbered TCs at this level; CRDCDH-3913/, CRDCDH-4006/, CRDCDH-4027/ ticket folders
│   ├── Pbac/               # TC01–TC17 at this level; CRDCDH-502/ and CRDCDH-2175/ (Katalon ticket folders)
│   ├── SuiteSetup/         # EnableAllPermissions (CRDC_PBAC restore, Master)
│   ├── DataSubmissions/    # DS flow by ticket folder (GC/CRDCDH-####/); metadata VR cases are under DataValidation/
│   ├── DataValidation/     # TSV VR cases (Excel also supported): GC|ICDC|CTDC/<ticket>/TC*.tsv (mirrors Katalon DataSubmissions tree)
│   ├── SubmissionRequest/
│   │   ├── CRDCDH-332/     # TC01 all fields
│   │   ├── CRDCDH-3948/    # TC01–TC04 SRF Save / import / Fed Lead (mirrors Katalon folder)
│   │   └── CRDCDH-3952/    # TC01 Section D date tooltips (may fail until CRDCDH-3978 on QA)
│   └── unit/               # no browser (locator, config, sheet, notes helpers)
├── src/crdc_pw/
│   ├── hub.py              # thin session the fixture yields (page, locators, settings, role)
│   ├── auth.py             # Login.gov OTP / Grant (fixture only; tests do not call this)
│   ├── config.py           # which yaml file, which role credentials
│   ├── pages/              # login, header, studies, programs, users, data_submissions_list, data_submission_details, release_notes
│   ├── locators/loader.py  # Katalon path → XPath string
│   └── utils/              # pbac_sheet, validation_results, static_content, otp
├── locators/CRDC/          # YAML catalog (was Object Repository/*.rs)
├── InputFiles/CRDC/        # PBACPermissions.xlsx, MetadataData/<case>/ (upload + expected TSVs), DSV_ValidationResults-mappings.xlsx
├── tools/                  # vendored crdc-datahub-cli-uploader (upload CLI case)
├── config/                 # dev / qa / qa2 (was Profiles/*.glbl)
├── auth/                   # saved Login.gov cookies (gitignored)
├── reports/                # HTML + failure screenshots (gitignored)
├── docs/                   # onboarding, suite catalog, Excel DS; port plans in docs/dev/
├── ui/                     # local Flask test-runner (python launcher.py)
└── launcher.py             # also launcher.command / launcher.bat
```

| If you used this in Katalon | Look here instead |
|---|---|
| `Test Cases/CRDC/AuxiliaryTests/TC08_ManageStudiesListAndFilter` | `tests/AuxiliaryTests/test_TC08_ManageStudiesListAndFilter.py` |
| `Test Cases/CRDC/AuxiliaryTests/CRDCDH-3913/TC01_CRDCDH-3913_ManageStudiesCsvExport` | `tests/AuxiliaryTests/CRDCDH-3913/test_TC01_CRDCDH-3913_ManageStudiesCsvExport.py` |
| `Test Cases/CRDC/AuxiliaryTests/TC11_MongoDBQuerySubmissions` | `tests/AuxiliaryTests/test_TC11_MongoDBQuerySubmissions.py` |
| `Scripts/CRDC/.../Script….groovy` | `tests/<Area>/test_TC##_….py` |
| `WebUI.closeBrowser()` + `loginToCrdcOtp` at the top of every script | `tests/conftest.py` (`hub` fixture) |
| `CustomKeywords.'utilities.Login.loginToCrdcOtp'` | `src/crdc_pw/auth.py` (called by the fixture, not the test) |
| `findTestObject` + `WebUI.click` inside that Groovy | `src/crdc_pw/pages/` (`LoginPage`, `HeaderPage`, list pages) |
| `PythonFiles/CRDC/GenerateOtp.py` | `src/crdc_pw/utils/otp.py` |
| Data File `CRDC/Pbac/Permissions` | `InputFiles/CRDC/PBACPermissions.xlsx` + `utils/pbac_sheet.py` |
| Object Repository `CRDC/Login/...` | `locators/CRDC/**/*.yaml` + `LocatorLoader` |
| `Profiles/CRDC_QA.glbl` / `GlobalVariable` | `config/qa.yaml` |
| Test Suite `CRDC_Smoke.ts` | `pytest -m CRDC_Smoke` (all 20 linked cases ported) |
| Test Suite `CRDC_Auxiliary.ts` | `pytest -m CRDC_Auxiliary` (13 of 13 runnable Katalon cases; TC15/TC16 and TC13/TC14 are combined create-then-edit; TC11 creates a DS then queries DocumentDB, skipped when Mongo is unset) |
| Test Suite `CRDC_PBAC.ts` | `pytest -m CRDC_PBAC` — TC01–TC17, CRDCDH-502, CRDCDH-2175, then **EnableAllPermissions** last (conftest order); serial, no `-n` |
| `Test Cases/CRDC/SuiteSetup/EnableAllPermissions` | `tests/SuiteSetup/test_EnableAllPermissions.py` |
| Test Suite `CRDC_DataValidation.ts` | `pytest -m CRDC_DataValidation` |
| `Test Cases/CRDC/DataSubmissions/GC/CRDCDH-686-Partial/TC08_...` | TSV: `tests/DataValidation/GC/CRDCDH-686-Partial/TC08_CRDCDH-686_VerifyInvalidIntegerValue.tsv` |
| `Test Cases/CRDC/DataSubmissions/GC/CRDCDH-697/TC01_...` | `tests/DataSubmissions/GC/CRDCDH-697/test_TC01_CRDC-VerifyDataSubmissionHeaders.py` |

### Fixture, page, test (no keyword layer)

Katalon had **no separate page layer**. `Login.groovy` was both the journey (`loginToCrdcOtp`) and the clicks (`findTestObject`, `setText`, `click`). This repo splits that Groovy class into a **fixture** (session) and **page objects** (screens). There is no `keywords/` package.

| | **Fixture** (`hub`) | **Page** (`pages/`) | **Utils** (`utils/`) | **Test** (`tests/`) |
|---|---|---|---|---|
| Question it answers | Who is signed in, on which tab? | What can you do *on this screen*? | How does Hub compare to a file / GitHub / TOTP? | What is the scenario, and did it pass? |
| Example | Login.gov OTP, saved cookies, `hub.role` | `open()`, `apply_filters()`, `markdown_text()` | `write_expected` / `compare_actual`, `published_notes_snippet` | `expect(studies.container).to_be_visible()` |
| Uses | `auth.py` + `LoginPage` / `HeaderPage` | Locator properties → YAML → Playwright (15s `BasePage.DEFAULT_MS`) | Excel, HTTP GET, `pyotp` | Page objects + optional utils + `expect` / `assert` |
| Test calls it? | Asks for `hub` (already signed in). Uses `auth.switch_user(hub, role)` only when the *scenario* changes user | Yes — `StudiesListPage(hub)` | Yes, when the case needs an oracle (TC01, later 3979) | This *is* the test |

Adding a new list case (TC12) does not touch `Hub` or `conftest.py`. You write a page object and a pytest file.

### What `hub` is

`hub` is **not** the Hub website. It is a thin Python object pytest builds **before** your test function runs: **one Chromium tab, already on Hub, already signed in as a role**. Tests construct page objects from it. It has no `studies` / `programs` / `login` / `header` fields.

Katalon equivalent: the moment *after* `navigateToCrdc()` + `loginToCrdcOtp('Admin')`, browser still open. That whole situation is `hub`.

| You write | What it is |
|---|---|
| `hub.page` | The browser tab |
| `hub.role` | `'Admin'`, `'Fedlead'`, … |
| `hub.locators` | Loaded YAML (`LocatorLoader`) — pages use this |
| `hub.settings` | URL + credentials for this run |

If a test only asks for `hub`, the role is **Admin**. A case that needs every role (TC18) parametrizes `hub` with `indirect=True` so each role gets a **new** browser — like Katalon `closeBrowser` between users, except each role is its own pytest result.

### Walkthrough: TC08 Manage Studies

Command: `pytest -m CRDC_Auxiliary -k TC08`.

**The test file itself** (`tests/AuxiliaryTests/test_TC08_ManageStudiesListAndFilter.py`) assumes `hub` is already signed in as Admin. The file is the scenario: open the list, check chrome, filter, assert rows.

```python
def test_TC08_ManageStudiesListAndFilter(hub: Hub) -> None:
    studies = StudiesListPage(hub)
    studies.open()
    expect(studies.container).to_be_visible()
    expect(studies.add_study).to_be_visible()
    studies.apply_filters(study_name="autoQA", program="AutoTest-Program")
    assert studies.row_count() >= 1
    assert any("autoQA" in cell for row in studies.read_table_rows() for cell in row)
```

Login already happened. Read **down** this list to see the clicks.

**1. Once per pytest process** — `tests/conftest.py`

- `settings` = `config/qa.yaml` (or whatever `CRDC_PROFILE` is)
- `locators` = `LocatorLoader()` reads every file under `locators/CRDC/` into memory (`"CRDC/Login/Login.gov-Btn"` → XPath). Same job as opening Object Repository.

**2. The `hub` fixture** (session setup, not the scenario)

1. Role defaults to `"Admin"` (TC08 does not parametrize).
2. If `AdminEmail` / `AdminPassword` / `AdminSecret` are blank → skip, not fail.
3. `ensure_storage_state("Admin")` — file lock on `auth/qa/Admin.json`. If the json is missing or the Hub header is not that role, Login.gov OTP writes it (once per role per worker). Other workers wait on the lock instead of OTPing the same account.
4. New Chromium context from that json (new tab per test, not a shared page).
5. `land_on_hub` — goto Hub URL; wait until Continue **or** the username is visible; click Continue only if the banner is what appeared. No 3s header + 5s banner wait on every test.
6. **Now** pytest calls your test function with `Hub(...)`.
7. After the test: close the **current** context (`WebUI.closeBrowser()`). `switch_user` may have replaced the page; teardown closes whatever Hub is using. Failure screenshots go on the HTML report under `reports/`.

**3. Inside `login_otp` (only when cookies were dead)** — `src/crdc_pw/auth.py`

The fixture session is the **story**. It does not contain XPaths. It calls the login **page**:

- `start_login_gov()` — Hub Login button, then Login.gov icon
- `submit_credentials(email, password)` — from the yaml, not the test
- Wait for OTP **or** Grant **or** rare extra pages (Rules of Use, NIH agree)
- If OTP: `totp_now(secret)` from `utils/otp.py`, then `submit_otp(code)`
- If Grant: `click_grant()`
- Then `header.username()` to confirm Hub is up

**4. Inside a page click** — `src/crdc_pw/pages/`

`studies.open()` (the line the **test** calls) goes to `HeaderPage.open_manage_studies()`, then waits for the list container. Tests assert `studies.container`; the page maps that to YAML via `_loc()`:

```
studies.container
    → _loc("CRDC/AILocators/Studies/List/Container")
    → LocatorLoader.get(path)     # YAML → XPath
    → page.locator(xpath)         # Playwright, this tab
    → wait until visible (15s Hub default), then read or click
```

The test never sees the XPath or the Katalon path. If a locator is wrong, the failure is usually in a **page** wait, not in the filter asserts.

**5. Back in the test** — already logged in

| Line | What it is doing |
|---|---|
| `StudiesListPage(hub)` | Bind the Manage Studies screen to this tab |
| `studies.open()` | User menu → Manage Studies, wait for the list |
| `expect(studies.container)` / `studies.add_study` | List chrome is up |
| `studies.apply_filters(study_name="autoQA", program="AutoTest-Program")` | Same filter values as Katalon |
| `assert` row count / `"autoQA"` in a cell | Fail if the filtered table is empty or off |

The fixture is how we signed in. Tests do not call `login_otp` again. They call `auth.switch_user(hub, role)` only when the *scenario* changes user (PBAC, SR TC03/TC04). Page objects take `hub` and read the live tab via `@property page`, so you do **not** rebuild them after `switch_user` unless you introduce a new screen type for that leg.

**Submission Request two modules:** list (`SubmissionRequestsListPage`) and form (`SubmissionRequestFormPage` — questionnaire UI, Excel section fill, and cross-route keywords such as `inquire_submission_request` (CRDCDH-4007 confirm-only return-to-user, no comment; Cancel then Confirm in 3948 TC03), approve, Full History tooltips, Download PDF, and open-by-study via internal list calls). Construct with `PageClass(hub)` only.

```
pytest
  load qa.yaml + all YAML locators          (session)
  open tab (+ maybe auth/qa/Admin.json)
  fixture: auth.LoginSession signs in as Admin
  yield Hub                                 ← test starts here, already on Hub
      TEST: StudiesListPage + expect/assert
  close tab
```

### If something fails, where to look

| Symptom | Open this first |
|---|---|
| Skip: missing AdminEmail | `config/qa.yaml` |
| Never reaches Hub / OTP timeout | `auth.py` then `pages/login.py` |
| Timeout on a button name you recognize | YAML under `locators/CRDC/` for that Katalon path |
| Logged in but username assert fails | `pages/header.py` |
| Timeout on Manage Studies / filters | `pages/studies.py` then YAML under `locators/CRDC/AILocators/Studies/` |
| Timeout on Release Notes / empty markdown | `pages/release_notes.py` then YAML under `locators/CRDC/AILocators/ReleaseNotes/` and Footer |
| PBAC Pass/Fail in Excel | `utils/pbac_sheet.py` and `OutputFiles/PBAC_Defaults_Results.xlsx` |
| Timeout on Data Submissions create / list filter | `pages/data_submissions_list.py` then YAML under `locators/CRDC/AILocators/DataSubmissions/List/` |
| Timeout on upload / Validate / VR table / error-details dialog | `pages/data_submission_details.py` then YAML under `locators/CRDC/DataSubmissions/` |
| VR vs expected TSV mismatch | `utils/validation_results.py` and `InputFiles/CRDC/MetadataData/<TC>/expected-ValidationResults/` |
| “Who even opened the browser?” | `tests/conftest.py` fixture `hub` |

### Other live cases (same pattern)

**TC09** is the Programs twin (`tests/AuxiliaryTests/test_TC09_ManageProgramsListAndFilter.py`): `ProgramsListPage(hub).open()`, then filters `AutoTest` / `autoQA`, then at least one row contains `auto`.

**TC18** only asserts that each role landed on Hub (header username, URL is Data Commons, not Login.gov). It parametrizes `hub` across the six roles; there is no list page after login.

**CRDCDH-4006** (`tests/AuxiliaryTests/CRDCDH-4006/test_TC_CRDCDH-4006_ReleaseNotesPage.py`, story CRDCDH-3974): footer → `/release-notes`, markdown visible, error alert hidden, CMS parity vs static-content branch, no YAML frontmatter in UI.

**PBAC defaults TC01–TC05** (`tests/Pbac/test_TC0*_CRDC-PbacDefaultPermissions-*.py`): Admin phase uses `crdc_pw.utils.pbac_helpers.verify_role_defaults_as_admin` + `PBACPermissions.xlsx`. Self phase: **Fedlead, Dcp, Admin** compare `{Role}-self` on Profile; **Submitter, User** assert PBAC panels are **not** visible on Profile (Katalon `verifyPbacPermissionDefaults` Submitter-self / User-self branch). Fixture starts as Admin; TC02/04/05 call `switch_user`. TC03 stays Admin for Admin-self. Standalone `pytest -m CRDC_PBAC -k TC01` leaves roles at sheet defaults; full `pytest -m CRDC_PBAC` runs **EnableAllPermissions** last ([tests/SuiteSetup/test_EnableAllPermissions.py](../tests/SuiteSetup/test_EnableAllPermissions.py): `ManageUsersPage.enable_all_permissions` per role).

**PBAC positives TC06–TC10**: Admin runs `edit_pbac_permissions(hub, role, "positive")` (reset, check enabled boxes, Save, and `write_expected(f"{role}-positive")`), then switches to the tested role and calls `verify_permissions_functional`. TC08 stays in the same Admin session. Flows use page objects (`HeaderPage`, DS/SR/list pages, `UserProfilePage`); `pbac_helpers` orchestrates only. Notification/email keys remain skipped with an info log, matching Katalon.

| Case | Role | Checked keys | Functional handlers | Notification keys skipped | Suite markers |
|---|---|---:|---:|---:|---|
| TC06 | Fedlead | 40 | 16 | 24 | `CRDC_PBAC` |
| TC07 | Dcp | 40 | 16 | 24 | `CRDC_PBAC`, `CRDC_Regression` |
| TC08 | Admin | 43 | 17 | 26 | `CRDC_PBAC`, `CRDC_Regression` |
| TC09 | Submitter | 30 | 9 | 21 | `CRDC_PBAC`, `CRDC_Regression`, `CRDC_Smoke` |
| TC10 | User | 18 | 6 | 12 | `CRDC_PBAC`, `CRDC_Regression` |

Dcp and Admin exercise the existing `data_submission:admin_submit` handler; Submitter and User exercise `access:request`. The workbook selects each role's checks. Offline validation covers unit tests, collection, and linting.

**PBAC negatives TC11–TC15** (`tests/Pbac/test_TC1*_CRDC-PbacUncheckedPermissions-*.py`): Admin runs `edit_pbac_permissions(hub, role, "negative")` (reset, uncheck enabled boxes twice, Save, `write_expected(f"{role}-negative")`), then switches to the tested role and calls `verify_permissions_functional(..., "negative")`. Negative PASS is `correctly *not* accessible.` Notification/email keys skip with the same info log as positive. **TC13** parametrizes `hub` as **Master** (Admin cannot uncheck Admin without losing Manage Users) and restores Admin **positive** in `try`/`finally`.

| Case | Role | Unchecked keys | Functional handlers | Notification keys skipped | Edit as | Suite markers |
|---|---|---:|---:|---:|---|---|
| TC11 | Fedlead | 43 | 18 | 25 | Admin | `CRDC_PBAC`, `CRDC_Regression` |
| TC12 | Dcp | 43 | 18 | 25 | Admin | `CRDC_PBAC`, `CRDC_Regression` |
| TC13 | Admin | 43 | 18 | 25 | **Master** + restore | `CRDC_PBAC`, `CRDC_Regression` |
| TC14 | Submitter | 14 | 9 | 5 | Admin | `CRDC_PBAC`, `CRDC_Regression` |
| TC15 | User | 26 | 12 | 14 | Admin | `CRDC_PBAC`, `CRDC_Regression` |

Standalone `pytest tests/Pbac -m CRDC_PBAC -k UncheckedPermissions` leaves Fedlead, Dcp, Submitter, and User optional boxes **unchecked** (TC13 restores Admin only). Run **EnableAllPermissions** before positives or smoke. Full `pytest -m CRDC_PBAC` still ends with Master EnableAll so optional boxes are checked again. None of these are in Katalon smoke. Filename order is TC11–TC15 then TC16–TC17; Katalon `CRDC_PBAC.ts` uses TC11, TC15, TC14, TC13, TC12 — do not reorder pytest unless a full-suite leftover fails.

**PBAC manage-scope TC16–TC17** (`tests/Pbac/test_TC16_CRDC-PbacManageScope-Admin.py`, `test_TC17_CRDC-PbacManageScope-Fedlead.py`): skip when `MongoUri` / `MongoDatabase` are empty so the rest of PBAC still runs. TC16: Admin positive, then Studies (Status=All) / Programs / Institutions / Users `table_total()` vs `Mongo.count` (`approvedStudies`, `organization` Active, `institutions` Active, `users`). TC17: Admin sets Fedlead positive, `switch_user("Fedlead")`, Users vs `users` `{role: "Federal Lead"}`. Markers `CRDC_PBAC`, `CRDC_Regression`.

**CRDCDH-502** (`tests/Pbac/CRDCDH-502/test_TC01_CRDCDH-502_AssignDataCommonsPersonnel.py`): Admin, Manage Users, **never Save**. Edit Dcp — Data Commons present, enabled, required asterisk, ≥ 2 options, Escape, Cancel. Edit Submitter — Role User / Submitter / Federal Lead / Admin keeps Data Commons hidden; Role Data Commons Personnel shows it; Cancel.

**CRDCDH-2175** (`tests/Pbac/CRDCDH-2175/test_TC01_CRDCDH-2175_RequestAccessStudiesInstitution.py`): Submitter, Profile, **never Submit**. Request Access tooltip, dialog Studies/Institution required, Organization absent, empty Submit helpers, Studies ≥ 2 labels, Institutions ≥ 2 ascending, type-in unique name, Cancel. `-k TC01` also matches these files; use the path to run one case.

The SR Submit handler's draft-save step follows CRDCDH-3948: after filling PI information, it sets a unique PI address, verifies Save is enabled, saves, and verifies status changes from NEW to IN PROGRESS before returning to the list. This makes a real edit even when the role's PI information is prefilled.

The Request Access check waits up to the standard 15-second Hub timeout for the profile button to become visible, returning False on timeout. This avoids checking visibility before the profile has rendered.

Run selections containing PBAC **serially**, including Smoke and Regression; do not use `-n`. Future live runs need an **Approved** SR visible to each tested role for `submission_request:reopen`, and Submitted/In Review SRs for reviewer roles. Applicable DS checks also need the GC `ATS - AutoTest-Study` study and the files under `InputFiles/CRDC/MetadataData/PBAC/`. Standalone positive runs leave enabled permissions and create SR/DS data through the existing handlers; standalone negative runs leave optional boxes unchecked except TC13’s Admin restore; the full PBAC selection ends with Master running EnableAllPermissions. No live login, permission changes, data creation, or seeding is part of the offline validation.

`navigate`, `closeBrowser`, viewport, and the first OTP stay in the fixture. Scenario clicks stay in the pytest file as page-object calls — not as raw XPaths.

**TC01 data submission headers** (`tests/DataSubmissions/GC/CRDCDH-697/test_TC01_CRDC-VerifyDataSubmissionHeaders.py`) is Submitter. Markers `CRDC_Smoke` and `CRDC_DSFlow`. After create, `read_summary_header()` on the detail page and test asserts (plus collaborators / submission name tooltips). No upload or Validation Results.

**Data View (DSFlow Wave 3)** — run `pytest tests/DataSubmissions/GC -m CRDC_DSFlow -k 'TC15 or TC14 or TC18'` serially as Submitter. TC15 checks export controls on an empty submission, without downloading. TC14 checks Delete tooltips without deleting. TC18 deletes the uploaded data files in its own new submission and verifies the node is empty or gone. TC14 and TC18 share `InputFiles/CRDC/MetadataData/CRDCDH-699_TC18/DataFiles/` and require Python 3.13+ and `SubmitterApiToken` for the selected profile.

**Data Explorer study list (DSFlow Wave 4)** — run `CRDC_PROFILE=qa pytest -m CRDC_DSFlow -k TC202` as Admin. This read-only test compares all pages with the `ReleaseStudies` aggregation on the same environment. It skips if `MongoUri` or `MongoDatabase` is empty and fails on connection or query errors. Run it separately from jobs that release or delete study data.

**Upload CLI cases** (`CRDCDH-1405 TC101` in smoke, `CRDC_DataFileUpload` CLI cases: [suite-catalog.md](suite-catalog.md)): the test creates a submission, then `upload_files_via_cli(hub, tc_name, "datafile")` (reads the submission id from the page URL, as Katalon does) (`pages/cli_uploader.py`) runs the vendored upload CLI in `tools/crdc-datahub-cli-uploader/`, the same job as Katalon's `CliUploader.uploadFilesViaCli`. It reads the data files straight from `InputFiles/CRDC/MetadataData/<tc>/DataFiles`, copies only the manifest folder's `.tsv`/`.txt` files to the test's temp folder (the CLI writes `<manifest>-final.tsv` there, so `InputFiles` stays clean), and checks the CLI output. A case that expects the CLI to reject files passes `expect_validation_errors=True` and then calls `verify_cli_error_messages(upload, tc_name)` (`utils/cli_verifications.py`), which compares the CLI's upload report errors per file with `<tc>/expected/*.tsv`. Needs `SubmitterApiToken` in your yaml (the test fails, not skips, without it), Python 3.13 or newer, and network access: each run does `pip install -r tools/crdc-datahub-cli-uploader/requirements.txt` first, as Katalon does. `CRDC_CLI_RETRIES`, `CRDC_CLI_OVERWRITE` and `CRDC_CLI_DRYRUN` are optional yaml keys.

**Data validation** cases (one `TC*.tsv` per case, a Steps table plus `# role` / `# enabled` settings lines, under `tests/DataValidation/`; `.xlsx` workbooks also load): collected when `excel_ds_validation.enabled` is true (default in profile examples). See [excel-ds-validation.md](excel-ds-validation.md). After validate, **699 / ICDC / CTDC** cases run `verify_error_details` then `verify_validation_results` (686-Partial is table-only). The marker is still named `CRDC_DataValidation_Excel`. DS create uses 25-char `auto-test_yyyyMMdd_HHxxxx` names (Hub max length; hex in the time segment for parallel `-n 4`). Run all: `pytest tests/DataValidation -m CRDC_DataValidation_Excel`; one case: add `-k TC08`. GC metadata VR (e.g. TC08 invalid integer) lives here only—not under `tests/DataSubmissions/`.

---

## Environments (Dev / QA / QA2)

Yaml holds **accounts and URLs**. It does not create Hub studies, programs, or users. After a DB wipe or a new empty env, follow **[environment-seed-checklist.md](environment-seed-checklist.md)** before expecting Smoke / DSFlow / PBAC to pass.

One gitignored YAML file per Hub environment, same idea as a Katalon profile:

| File | Katalon profile | Hub |
|---|---|---|
| `config/dev.yaml` | `CRDC_Dev` | https://hub-dev.datacommons.cancer.gov/ |
| `config/qa.yaml` | `CRDC_QA` | https://hub-qa.datacommons.cancer.gov/ |
| `config/qa2.yaml` | `CRDC_QA2` | https://hub-qa2.datacommons.cancer.gov/ |
Each file holds **`base_url` plus the six role accounts** (`AdminEmail` / `AdminPassword` / `AdminSecret`, and the same for Fedlead, Dcp, Submitter, User, Master). `*Secret` is the Login.gov TOTP seed, not the six-digit code.

Committed templates (URLs filled, secrets blank):

- `config/dev.yaml.example`
- `config/qa.yaml.example`
- `config/qa2.yaml.example`

**How the framework picks an environment:** the shell variable `CRDC_PROFILE`. Allowed values: `dev`, `qa`, `qa2`. If you do not set it, it defaults to **`qa`**.

```bash
# uses config/qa.yaml
pytest -m CRDC_Auxiliary

# uses config/qa2.yaml
CRDC_PROFILE=qa2 pytest -m CRDC_Auxiliary
```

Editing `qa2.yaml` does nothing unless `CRDC_PROFILE=qa2`. There is no pytest `--profile` flag yet.

Do **not** commit `config/qa.yaml` (or dev/qa2). They contain passwords and TOTP seeds.

---

## Setup (first time)

### 1. Prerequisites

- macOS or Linux
- **Python 3.11 or newer** (`python3 --version`)
- Git
- Access to the Hub automation accounts (ask the team for the Katalon profile values, or copy them from `crdc-dh-automation` `Profiles/CRDC_QA.glbl` on a machine that already has them)

Chromium is installed in step 3; you do not need to install Chrome separately.

### 2. Clone and enter the repo

```bash
cd crdc-dh-automation-pw
```

### 3. Virtualenv, package, browser

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
playwright install chromium
```

Stay in the venv for later commands (`which python` should point at `.venv`).

On Windows (PowerShell): `.venv\Scripts\Activate.ps1` instead of `source .venv/bin/activate`.

### 4. Credentials

```bash
cp config/qa.yaml.example config/qa.yaml
```

Open `config/qa.yaml` and fill Email / Password / Secret for every role you need. Copy from the matching Katalon profile (`CRDC_QA` for qa). Blank roles are **skipped**, not failed. Also copy `SubmitterApiToken` from the Katalon profile if you run the upload CLI cases (smoke includes one); that case fails when it is empty. For Auxiliary TC11, copy `G_MongoUri` / `G_MongoDatabase` into `MongoUri` / `MongoDatabase` (DocumentDB needs VPN/allowlist). TC11 **skips** when they are empty.

For QA2 or Dev:

```bash
cp config/qa2.yaml.example config/qa2.yaml
# fill, then:
CRDC_PROFILE=qa2 pytest -m CRDC_Auxiliary
```

### 5. Confirm unit tests (no Hub, no accounts)

```bash
pytest tests/unit -m unit
```

All of these should pass on a fresh clone, even before you fill `qa.yaml`.

Optional lint (not required to run tests, does not run on `git commit`): `pip install -e ".[dev]"` then `ruff check src tests` and `mypy src/crdc_pw`. Optional local UI: `pip install -e ".[ui]"` then `python launcher.py`.

---

## Run tests

Always activate the venv first (`source .venv/bin/activate`). Case-by-case lists: [suite-catalog.md](suite-catalog.md).

### Local test-runner UI

Same idea as the STS / Datacomns runners: pick **Dev / QA / QA2** and a suite, watch the log in the browser. The **Test** dropdown defaults to All (the whole suite); pick a case to run one collected node. Smoke, PBAC, Data Submissions (DSFlow), and **Serial (remainder)** run EnableAll first (Smoke, DSFlow, and Serial also restore after) when Test is All. PBAC, Smoke, and Serial stay serial. **Parallel (xdist)** runs `CRDC_Parallel` with `-n 4` when Test is All. Windows does not need Git Bash.

```bash
pip install -e ".[ui]"
python launcher.py
```

Or double-click `launcher.command` (macOS) / `launcher.bat` (Windows). Live suites need `config/<profile>.yaml` (copy the `.example` and fill it); Unit can run from the example fallback. The UI does not print that file. Tick **Headed** to watch Chromium (`--headed`); it does nothing for Unit. Closing the launcher stops an in-progress pytest run so shared Hub accounts are not left mid-test.

### Command line

Always activate the venv first (`source .venv/bin/activate`). Case-by-case lists: [suite-catalog.md](suite-catalog.md).

| What | Command |
|---|---|
| Unit (no browser) | `pytest tests/unit -m unit` |
| Katalon Auxiliary suite | `pytest -m CRDC_Auxiliary` |
| Katalon Smoke (all 20 linked cases; includes PBAC TC09 and the CLI case) | `pytest -m CRDC_Smoke` — serial |
| Katalon CTDC suite (partial: 699 TC101, TC103, PW extra TC104) | `pytest -m CRDC_CTDCSuite` — serial |
| Parallel (PW-only; isolation-safe Hub cases, cookies warm) | `pytest -m CRDC_Parallel -n 4 --dist loadfile` — not `ci/run_suite.sh` |
| Serial remainder (everything live not on Parallel) | `pytest -m 'not unit and not CRDC_Parallel'` — serial; EnableAll wrap |
| Katalon PBAC suite (TC01–TC17 + 502 + 2175 + EnableAll restore) | `pytest -m CRDC_PBAC` — serial; do not use `-n` |
| Same, watch the browser | `pytest -m CRDC_Auxiliary --headed` |
| TC18 one role | `pytest -m CRDC_Auxiliary -k Admin` |
| TC08 Manage Studies list only | `pytest tests/AuxiliaryTests/test_TC08_ManageStudiesListAndFilter.py` |
| TC09 Manage Programs list only | `pytest tests/AuxiliaryTests/test_TC09_ManageProgramsListAndFilter.py` |
| PBAC defaults TC01–TC05 (no EnableAll restore) | `pytest tests/Pbac -m CRDC_PBAC -k DefaultPermissions` |
| PBAC positives TC06–TC10 (no EnableAll restore) | `pytest tests/Pbac -m CRDC_PBAC -k 'CheckedPermissions and not UncheckedPermissions'` — serial |
| PBAC negatives TC11–TC15 (Admin restore in TC13 only) | `pytest tests/Pbac -m CRDC_PBAC -k UncheckedPermissions` — serial; EnableAll after |
| TC01 PBAC Fedlead only | `pytest tests/Pbac/test_TC01_CRDC-PbacDefaultPermissions-Fedlead.py -m CRDC_PBAC` |
| PBAC TC06 Fedlead functional only | `pytest tests/Pbac/test_TC06_CRDC-PbacCheckedPermissions-Fedlead.py -m CRDC_PBAC` |
| PBAC TC13 Admin unchecked (Master) | `pytest tests/Pbac/test_TC13_CRDC-PbacUncheckedPermissions-Admin.py -m CRDC_PBAC` |
| PBAC TC16/TC17 manage-scope vs DocumentDB | `pytest tests/Pbac/test_TC16_CRDC-PbacManageScope-Admin.py tests/Pbac/test_TC17_CRDC-PbacManageScope-Fedlead.py` |
| PBAC CRDCDH-502 / 2175 | `pytest tests/Pbac/CRDCDH-502 tests/Pbac/CRDCDH-2175` |
| EnableAllPermissions only (Master) | `pytest tests/SuiteSetup/test_EnableAllPermissions.py` |
| Katalon Data Validation suite | `pytest -m CRDC_DataValidation` |
| TC08 invalid integer (GC metadata VR) | `pytest tests/DataValidation -m CRDC_DataValidation_Excel -k TC08` |
| TC01 DS summary headers (CRDCDH-697) | `pytest -m CRDC_Smoke -k VerifyDataSubmissionHeaders` |
| **All DS validation cases** | `pytest tests/DataValidation -m CRDC_DataValidation_Excel` |
| **One DS validation case** (e.g. TC08) | `pytest tests/DataValidation -m CRDC_DataValidation_Excel -k TC08` |
| Auxiliary CRDCDH-3913 / 4006 / 4027 | `pytest tests/AuxiliaryTests/CRDCDH-3913 tests/AuxiliaryTests/CRDCDH-4006 tests/AuxiliaryTests/CRDCDH-4027` |
| CRDCDH-3948 SR TC01–TC04 | `pytest -m CRDC_SubmissionRequests -k 3948` |
| CRDCDH-3948 TC03 only (4007 return-to-user: Cancel stays IN REVIEW, Confirm → INQUIRED, then history + PDF) | `pytest -m CRDC_SubmissionRequests -k TC03_CRDCDH_3948` — needs FE **CRDCDH-4010** on the Hub env |
| CRDCDH-3952 Section D date tooltips | `pytest -m CRDC_SubmissionRequests -k 3952` |
| TC18 file only | `pytest tests/AuxiliaryTests/test_TC18_LoginAllRolesAndSwitchUser.py` |
| Against QA2 | `CRDC_PROFILE=qa2 pytest -m CRDC_Auxiliary` |

TC18 is Katalon **TC18_LoginAllRolesAndSwitchUser** (`CRDC_Auxiliary`, not `CRDC_Smoke`) at `tests/AuxiliaryTests/test_TC18_LoginAllRolesAndSwitchUser.py`. It checks that each role lands on Hub (username in the header, URL is Data Commons, not Login.gov). The `test_` prefix is required so pytest collects the file; the rest of the name matches Katalon.

Every run writes `reports/report-YYYYMMDD-HHMMSS.html` (gitignored, Katalon-style new file per run). Override with `--html=path`. A failed live test embeds a full-page screenshot in that HTML and writes a PNG under `reports/screenshots/`.

Useful pytest extras:

```bash
pytest -m CRDC_Auxiliary --headed --slowmo 300   # slow the UI down to watch
pytest -m CRDC_Parallel -n 4 --dist loadfile         # isolation-safe Hub cases only
pytest -m 'not unit and not CRDC_Parallel'           # serial remainder (PBAC, leftover DS, Excel)
pytest tests/unit -m unit -q                         # quieter (leave -n off)
```

Failed live tests keep a Playwright trace of the **Hub tab** under `test-results/` (gitignored). OTP setup windows are not traced. Passing tests do not keep a zip unless you pass `--tracing=on`.

```bash
playwright show-trace test-results/**/trace.zip
```

The folder name matches the test file (for example `tests-auxiliarytests-test-tc08-...`). The viewer is local, not Hub: timeline, action list (the last wait is often the failure), before/after DOM snapshots, and network. TC01 (`switch_user`) can write `trace.zip` and `trace-2.zip`. Locally, `--headed` is usually enough to watch Login.gov.

---

## Saved sessions (`auth/`)

The first successful Login.gov login for a role writes cookies to:

```
auth/<profile>/<Role>.json
```

Example: `auth/qa/Admin.json`. That folder is gitignored.

The next run’s first worker for that role opens Hub and checks the header. If the Hub session (`connect.sid`) is still valid, OTP is skipped and later tests only load the json. If it expired, one retry OTPs and overwrites the file. Tests do not re-check the header on every case. Parallel is opt-in on `CRDC_Parallel` only (`pytest -m CRDC_Parallel -n 4 --dist loadfile`). Do not pass `-n` on Smoke, PBAC, or Regression.

If login looks “stuck” on an old user or a bad cookie:

```bash
rm -rf auth/qa
```

Then rerun smoke. You will pay OTP once per role again.

A **FileLock** on `auth/<profile>/<Role>.json.lock` serializes OTP for the same account, so `pytest -n 4` is safe. Different roles may OTP in parallel. Do not put `-n` in `pytest.ini` (first-time OTP and unit tests stay serial unless you pass `-n` yourself).

---

## Porting a Katalon case

When you copy a case over:

- Keep the **TC name** in the module docstring or test name so Xray / ticket mapping still works
- Port the **steps and assertions**, not `WebUI.delay`, JS clicks, or stale-element retries
- Put new locators in YAML under `locators/CRDC/`, not as XPath strings in the test
- Put Hub actions in `pages/`. The pytest file is the Katalon script **after** login: scenario + asserts, not Selenium
- Do not open the browser or call `login_otp` in the test; ask for `hub` (already signed in). Use `auth.switch_user(hub, role)` only when the scenario changes role
- Do not close the browser in the test; the fixture does that

---

## GitHub Actions (CI)

CI is **GitHub Actions**, not Jenkins. The workflow is `workflow_dispatch` only for now (not on every PR or on a schedule). Default integration branch is **`develop`**.

Because `qa.yaml` is gitignored, a checkout does **not** contain passwords.

- **Unit job:** always runs (ruff, mypy, unit tests). Uses `*.yaml.example` (URLs only). No secrets needed.
- **Smoke job:** run the workflow by hand, tick `run_smoke`, and pick a profile. GitHub Environments named `dev` / `qa` / `qa2` hold the same Katalon secret names (plus `SubmitterApiToken` for the upload CLI). A step runs `python ci/write_profile_yaml.py` to write `config/<profile>.yaml` on the runner, then `bash ci/run_suite.sh CRDC_Smoke` runs EnableAllPermissions (checked, so a skipped setup stops the run), the suite, and a restore, serially with `--tracing=off`, and the job uploads the reports (no traces). `ci/run_suite.sh` is also the command another pipeline should call; see "Running from another pipeline" in `ci/README.md`. Checkout never contains the gitignored yaml files.

Details: [ci/README.md](../ci/README.md).

---

## Troubleshooting

| What you see | Likely cause | What to do |
|---|---|---|
| `SKIPPED` … Missing AdminEmail | `config/qa.yaml` missing or blank | Copy the example and fill secrets |
| Tests hit QA2 by accident | `CRDC_PROFILE` still set in the shell | `echo $CRDC_PROFILE`; unset it or set `qa` |
| Timeout on OTP / Grant | Login.gov or Hub slow; OTP window | Rerun; Grant can take 30s+. Do not start a second login for the same user |
| Username empty / still on login.gov | Session expired or login failed | `rm auth/<profile>/<Role>.json` and rerun `--headed` |
| `Profile config not found` | Typo in `CRDC_PROFILE` | Must be exactly `dev`, `qa`, or `qa2` |
| Unit tests fail on locators | Incomplete clone | `locators/CRDC/` must be present |
| `playwright` / browser missing | Step 3 skipped | `pip install -e .` then `playwright install chromium` |
| Wrong Python | venv not active | `source .venv/bin/activate` |

---

## What not to commit

- `config/dev.yaml`, `qa.yaml`, `qa2.yaml`
- `.env` (leftover; this project does not use it anymore)
- `auth/**` session JSON
- `.venv/`

The `*.yaml.example` files **are** committed (no secrets).

---

## Where to look next

| Topic | Place |
|---|---|
| This onboarding | `docs/onboarding.md` |
| Port plans (Katalon gap list, SDM 4027) | [dev/](dev/) |
| Short project README | `README.md` |
| CI / GitHub secrets | `ci/README.md` |
| Migration plan (phases, what to port vs drop) | `ai/crdc/Playwright-Migration-Plan.md` in the sibling `ai` tree |
| Katalon source of truth (until cutover) | `crdc-dh-automation` |
| Object repository YAML | `locators/CRDC/` |

Questions about accounts or which environment to use for a given ticket: ask the QA lead.
