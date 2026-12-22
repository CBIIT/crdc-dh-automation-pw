# CRDC Data Hub — environment seed checklist

Use this after a **DB wipe / migration** when Hub QA / QA2 / Dev is empty and Playwright (and remaining Katalon) tests start failing until fixtures are recreated.

Copied from sibling [`crdc-dh-automation/ENVIRONMENT_SEED_CHECKLIST.md`](../../crdc-dh-automation/ENVIRONMENT_SEED_CHECKLIST.md). Both repos share the **same Hub fixtures**. Keep this file in sync when a seed row changes.

Tests **create most data submissions themselves**. They do **not** create Hub users, institutions, programs, or approved studies. Those must exist first.

Do **not** put passwords, TOTP secrets, API tokens, AWS keys, or Mongo URIs in this file. Those live in gitignored `config/dev.yaml`, `qa.yaml`, and `qa2.yaml` (same values as Katalon `Profiles/CRDC_*.glbl`).

---

## How to use

Work top to bottom. Check each box in Hub UI (or Admin APIs) for the target env (`base_url` in `config/<profile>.yaml`).

1. Institutions
2. Programs
3. Studies (Manage Studies by default; approved SR only when a test requires it)
4. Automation users, roles, study access, display names
5. Role permissions (`EnableAllPermissions`)
6. Pre-existing DS / Data Explorer seed
7. Email / Gmail / Login.gov (accounts exist; secrets in yaml)
8. Env-specific IDs that must be updated in config after a wipe

Then run EnableAll once, then smoke:

```bash
pytest tests/SuiteSetup/test_EnableAllPermissions.py
pytest -m CRDC_Smoke
```

Or `bash ci/run_suite.sh CRDC_Smoke` / local UI suite **All** (EnableAll wrap).

---

## 1. Institutions

Hub may load NIH institution names from a catalog. After a **full** wipe, confirm the dropdown is populated. Tests fail if these exact strings are missing.

| Institution | Why |
|---|---|
| **21MEDTECH LLC** | SR `InputFiles/CRDC/SubmissionRequest.xlsx` sheet `section-a` **row 2** — TC01 AllFields. If the Submitter profile already has a PI institution, AllFields **skips** that field, so the profile value must match this row (or leave PI institution empty so the test fills it). |
| **2WITECH SOLUTIONS LLC** | `section-a` row 3 (other SR cases that use that row) |
| **3-C INSTITUTE FOR SOCIAL DEVELOPMENT** | `section-a` row 4 |
| **AutoTest-Institution** | Custom fixture. PBAC / email Request Access (`CRDCDH-2175`). **Must be created** if it is not in the NIH catalog. |

Request Access needs **at least two** institutions in the dropdown.

---

## 2. Programs (Manage Programs)

Hub programs (not the program *node* inside uploaded TSVs).

| Program name | Abbreviation / notes | Why |
|---|---|---|
| **AutoTest-Program** | DS list / Manage Studies filters use this **name**. Default DS header Program is **`AUTOPROGRAM`** (abbreviation on the study used by TC01 headers). For CRDCDH-3839 the **approved SR snapshot** must have acronym **ATP**, name **AutoTest-Program**, full description **`test program description`** (auto-pop does not use the current Hub abbreviation if it differs from the SR). | TC08/TC09/TC10, 3839, Playwright TC08 |
| **auto_program** | Exact dropdown value in Auxiliary TC13 Create New Study. | TC13 Create New Study |
| **auto_program-api** | Abbreviation **`AUTOPROGRAMAPI`**. Hub program for the CDS API fixture study. Matches `InputFiles/CRDC/API/program-stage.tsv` in Katalon. | CRDC_API (not ported yet) |
| **NCI National Clinical Trials Network** | Short name / abbreviation **NCTN**. Needed on the **CTDC 3839 SR** (and as a Hub program if the SR program field is a Hub dropdown). | CRDCDH-3839 TC03 |
| **auto_program-cv** | Optional Hub grouping for study `autoQA - AutomationQA_CV`. Same string is the **GC metadata** program name in `InputFiles/CRDC/MetadataData/CRDCDH-1051_TC25/GC_program_v10.0.0.tsv` (and TC26). Tests never select this in Manage Programs. | GC CRDCDH-1051 TC25/TC26 leftovers |
| **auto_program-cv-icdc** | Optional Hub grouping for `autoQA - AutomationQA_CV_ICDC`. Also the **ICDC metadata** `program_name` in Katalon `InputFiles/CRDC/MetadataData/TC39/ICDC_program.tsv` (`AUTOPROGRAMCVICDC`). PW has not ported TC39; tests do not click this Hub program. | ICDC CRDCDH-1051 TC39 (Katalon) |
| **auto_program-cv-ctdc** | Optional Hub grouping for `autoQA - AutomationQA_CV_CTDC`. **Not** in CTDC upload data (Katalon TC38 uses MATCH / NCTN in the TSV). Create DS only needs the **study**. PW has not ported TC38. | CTDC CRDCDH-1051 TC38 (Katalon) |
| **auto_program-cv-CRDCDH-3138** | Optional grouping; TC27 comments refer to this program. The **study** picker is `autoQA - AutomationQA_CV-CRDCDH-3138`. | Cross-validation leftovers |

Data Concierge on programs should be the DCP user display name: **`pbac.dcp-automation Please Do Not Edit`**.

Uploaded metadata often uses TSV program acronym **AUTOPROGRAM** / name **auto_program**. That is **inside the DS**, not a second Hub program unless you want them to match.

---

## 3. Studies

Create Data Submission picker label is **`{acronym} - {name}`** (exact match, whitespace-normalized).

**Submitter (and any role that creates a DS) must have access** to every study they select.

Playwright constants: `DS_AUTOMATION_STUDY_CREATE` / `_CV` / `_CV_3138` in `src/crdc_pw/pages/data_submission_details.py`; `AUTOMATION_STUDY_DS` in `src/crdc_pw/utils/pbac_helpers.py`.

### 3.1 Core studies (Manage Studies unless noted)

**Default: Admin → Manage Studies → Add Study.** Fill acronym, name, program, commons, access, and dbGaP from the table. Keep the study **Active** and grant Submitter/DCP access. This is enough for Create DS, validation, CV, email, PBAC, smoke, and Data Explorer seed.

**Exception — CRDCDH-3839 only:** auto-pop reads the **approved SR snapshot**, not the Manage Studies row. For those two studies: new SR → fill the fields in §3.3 → Submit → Fed Lead approve. Do **not** edit program/study fields after approve (edits do not backfill auto-pop). Do **not** attach a later SR to a hand-built study with the same picker label.

| Picker label | Acronym | Name | Commons | Access / dbGaP | How to create | Used by |
|---|---|---|---|---|---|---|
| `autoQA - AutomationQA_Study` | autoQA | AutomationQA_Study | **GC, ICDC, CTDC** (same study must be selectable for all three models) | Controlled; Hub program abbreviation shown on DS header must be **`AUTOPROGRAM`**. TSV metadata often uses `phs674534` / study_id `phs769076`. | **Manage Studies** | Default DS tests, smoke, DataValidation, ICDC/CTDC suites, Playwright `DS_AUTOMATION_STUDY_CREATE` |
| `ATS - AutoTest-Study` | ATS | AutoTest-Study | **GC** | Open or Controlled as in env | **Manage Studies** | PBAC create DS, email DS tests, CRDCDH-1163 TC17, Playwright `AUTOMATION_STUDY_DS` |
| `autoQAdbGaPID - AutomationQA_dbGaPID` | autoQAdbGaPID | AutomationQA_dbGaPID | **GC** | **Registered dbGaP ID = `phs123456`** (no version) | **Manage Studies** (set dbGaP on the study) | CRDCDH-3140 TC01/TC02/TC03 (Katalon; not ported yet) |
| `AUTOQA - AutomationQA_CRDCDH-3839` | AUTOQA | AutomationQA_CRDCDH-3839 | **GC and ICDC** | Open; **phs on SR = literal `N/A`**. Description `CRDCDH-3839`. Program **AutoTest-Program / ATP / `test program description` on the SR at approval.** | **Approved SR only** (§3.3) | CRDCDH-3839 TC01 (GC), TC02 (ICDC) — not ported yet |
| `AUTOQA - AutomationQA_CRDCDH-3839-CTDC` | AUTOQA | AutomationQA_CRDCDH-3839-CTDC | **CTDC** | dbGaP **`phs003839`**. Program short name **NCTN**, program name **NCI National Clinical Trials Network**, full description **`test program description`**. | **Approved SR only** (§3.3) | CRDCDH-3839 TC03 — not ported yet |
| `autoQA - AutomationQA_CV` | autoQA | AutomationQA_CV | **GC** | Dedicated CV study | **Manage Studies** | CRDCDH-1051 TC25/TC26, CRDCDH-1390 TC40 (`DS_AUTOMATION_STUDY_CV`) |
| `autoQA - AutomationQA_CV-CRDCDH-3138` | autoQA | AutomationQA_CV-CRDCDH-3138 | **GC** | Dedicated CV study. **No leftover Submitted/Released DS** on this study when TC27 starts. | **Manage Studies** | CRDCDH-3138 TC27 (`DS_AUTOMATION_STUDY_CV_3138`) |
| `autoQA - AutomationQA_CV_ICDC` | autoQA | AutomationQA_CV_ICDC | **ICDC** | Dedicated CV | **Manage Studies** | ICDC CRDCDH-1051 TC39 |
| `autoQA - AutomationQA_CV_CTDC` | autoQA | AutomationQA_CV_CTDC | **CTDC** | Dedicated CV | **Manage Studies** | CTDC CRDCDH-1051 TC38 |
| `automation_CompletedStudy - AutomationCompletedStudy` | automation_CompletedStudy | AutomationCompletedStudy | **GC** | See §5.3 Data Explorer | **Manage Studies**, then a **Released** (Explorer-visible) DS | CRDCDH-3026 TC201 |
| `autoQA - AutomationQA_API_Tests` | autoQA | AutomationQA_API_Tests | **CDS** | Program **auto_program-api** / **AUTOPROGRAMAPI**. dbGaP **`phs0098688`**. After create, set yaml **`ApiStudyId`** to the Hub study UUID (see §7). Grant Submitter access. | **Manage Studies** | CRDCDH-1526 / 1551 — Katalon CRDC_API, not ported yet |

### 3.2 3140 dbGaP rules (same study, three tests)

Registered Hub dbGaP must be **`phs123456`**.

| Test | Uploaded `phs_accession` | Expected |
|---|---|---|
| TC01 | `phs123456` | 0 validation errors |
| TC02 | `phs123456.v1.p1` | 0 errors (major portion match) |
| TC03 | `phs001234` | Error: dbGaPID mismatch |

### 3.3 3839 SR field checklist (copy onto the form before Submit)

**GC/ICDC study `AUTOQA - AutomationQA_CRDCDH-3839`**

- Program name: `AutoTest-Program`
- Program acronym: `ATP`
- Program full description: `test program description`
- Study name: `AutomationQA_CRDCDH-3839`
- Study acronym: `AUTOQA`
- Study description: `CRDCDH-3839`
- dbGaP / phs: `N/A`
- Data Commons: GC (ICDC tests reuse the same approved study)

**CTDC study `AUTOQA - AutomationQA_CRDCDH-3839-CTDC`**

- Program short name: `NCTN`
- Program name: `NCI National Clinical Trials Network`
- Program full description: `test program description`
- Study name / acronym / description: `AutomationQA_CRDCDH-3839-CTDC` / `AUTOQA` / `CRDCDH-3839`
- dbGaP: `phs003839`

A hand-built Manage Studies row with the same picker label will let Create DS succeed and then fail validate (missing required auto-pop fields). **Do not “fix” it with a later SR.** Inactive/rename the manual study, then approve a new SR.

---

## 4. Automation users and roles

Playwright `auth.ensure_storage_state` / `switch_user` reads `{Role}Email` / `{Role}Password` / `{Role}Secret` from `config/<profile>.yaml`.

| Yaml key (role) | Manage Users search token | Display name / notes | Login email (same on QA / QA2 / Dev) | Hub role |
|---|---|---|---|---|
| **Master** | (must be able to open Manage Users and edit **every** role matrix) | Super-admin for `EnableAllPermissions` | `qa+crdc-automation-master@essential-soft.com` | Admin |
| **Admin** | `pbac.Admin-automation` | Admin automation user | `qa+crdc-automation-admin@essential-soft.com` | Admin |
| **Fedlead** | `pbac.Fedlead-automation` | Federal Lead | `qa+crdc-automation-fedlead@essential-soft.com` | Federal Lead |
| **Dcp** | `pbac.Dcp-automation` | Display name must be **`pbac.dcp-automation Please Do Not Edit`**. Assign Data Commons (**GC**, plus **ICDC** / **CTDC** if those suites run). CRDCDH-502 expects the Data Commons list to have **at least 2** options. | `qa+crdc-automation-dcp@essential-soft.com` | Data Commons Personnel |
| **Submitter** | `pbac.Submitter-automation` | Display name must be **`pbac.submitter-automation Please Do Not Edit`** (DS list filter TC10). | `qa+crdc-automation-submitter@essential-soft.com` | Submitter |
| **User** | `pbac.User-automation` | User role (email SR tests, PBAC) | `qa+crdc-automation-user@essential-soft.com` | User |
| **AlternateSubmitter** | (second submitter; not in `pbac.*-automation` search) | Second Submitter. **Must have access to `ATS - AutoTest-Study`**. DS Config Change email To: | `qa+sohil-sub@essential-soft.com` | Submitter |

Login.gov accounts **survive** a Hub DB wipe. After a wipe, re-create the **Hub** user records, map each email to the role above, keep TOTP in the yaml, and re-grant study access. Do not put passwords or TOTP secrets in this document.

### 4.1 Study access (minimum)

| User | Must be able to see / create DS for |
|---|---|
| Submitter | All studies in §3.1 (GC/ICDC/CTDC as applicable) |
| Dcp | Same studies (validate, submit/release/reject, cross-validate, list/sort/paginate) |
| Fedlead | Approve/reject/inquire SRs; email To on SR Available for Review |
| AlternateSubmitter | `ATS - AutoTest-Study` |
| User | Can Request Access to **AutoTest-Study** / **AutoTest-Institution** (email + PBAC Request Access) |
| Admin / Master | Manage Users, Studies, Programs; PBAC |

### 4.2 Permissions

After a wipe (or after a PBAC “unchecked” suite), run:

```bash
pytest tests/SuiteSetup/test_EnableAllPermissions.py
```

That logs in as **Master**, opens Manage Users, and sets **positive** permissions for Admin, Dcp, Fedlead, Submitter, User from `InputFiles/CRDC/PBACPermissions.xlsx`.

Smoke, DSFlow, DataFileUpload, DataValidation, and Serial remainder wrap EnableAll via `ci/run_suite.sh` / the local UI when Test is **All**. **A single case from the dropdown does not** — run EnableAll once after a wipe before Smoke.

Source of truth for checkboxes and email templates: **`InputFiles/CRDC/PBACPermissions.xlsx`**.

---

## 5. Data submissions — what must already exist vs what tests create

### 5.1 Tests create their own DS (no pre-seed required)

Almost all DataValidation / DSFlow / DataFileUpload / email DS cases:

1. Create DS on a fixture study
2. Upload / validate / submit / release / complete as the test needs
3. Leave leftovers (Canceled / Rejected / In Progress)

These studies must **not** already have **Submitted or Released** DS when the listed tests start. After a failed run, cancel/reject/delete those leftovers:

| Study name filter | Test |
|---|---|
| `AutomationQA_CV-CRDCDH-3138` | CRDCDH-3138 TC27 |
| `AutomationQA_Study` | CRDCDH-1042 TC23 (delete; not ported yet). Also keep CV studies (`AutomationQA_CV`, `AutomationQA_CV_ICDC`, `AutomationQA_CV_CTDC`) free of Submitted/Released before 1051 / 1390. |

### 5.2 Must pre-seed (will fail immediately if missing)

| What | Status | Why |
|---|---|---|
| At least **one** DS whose name contains **`auto`**, program **AutoTest-Program**, submitter **`pbac.submitter-automation Please Do Not Edit`**, commons **GC**, status **Submitted or In Progress** | Submitted and/or In Progress | Smoke **TC10** Data Submissions list filter (`expect at least 1` row). |
| Enough DS **visible to DCP** for pagination | any | Smoke **TC04** — DCP list, default **20** rows/page. After a wipe the DCP list may be empty; create dummy GC DS or run DS-create tests as DCP first. |
| At least one SR for Submitter in **New or In Progress** | New / In Progress | Smoke **TC12** SR list filter |
| At least one Manage Studies row matching filter **autoQA** + program **AutoTest-Program** | Active | Smoke **TC08**, CRDCDH-3913 export |
| At least one Manage Programs row matching **AutoTest** / study **autoQA** | Active | Smoke **TC09** |
| **Data Explorer seed** — see next section | Released (Explorer) | CRDCDH-3026 TC201 |

### 5.3 Data Explorer / Completed study (CRDCDH-3026)

Manual seed (test does **not** create the DS):

1. Study picker: `automation_CompletedStudy - AutomationCompletedStudy`
2. Create a GC metadata DS as Submitter
3. Upload `InputFiles/CRDC/MetadataData/CRDCDH-3026/`
4. Validate, Submit, DCP Cross-validate / Release so it appears in **Data Explorer**
5. Filter Explorer by study acronym `automation_CompletedStudy`

Do **not** share CRDCDH-3026 node IDs (`hello1`, `auto_cons_*`, `AUTOPROGRAM`, the seed file GUIDs) with other tests. Hub `release` is keyed by data commons + node type + node ID, so a Delete Complete on those IDs removes the study from Data Explorer even when the Hub study is different. CRDCDH-1042 / 1042-2 use `d1042_*` / `D1042PGM` for this reason.

Known: Explorer visibility is the Released `study` node in `release`, not `submissions.status=Completed`. After a colliding Delete, re-Release+Complete the 3026 New/Update DS; a full env reseed is not required.

### 5.4 Header assertions (TC01 VerifyDataSubmissionHeaders)

Hardcoded expectations after create on `autoQA - AutomationQA_Study`:

| Header | Expected |
|---|---|
| Study | `autoQA` |
| Program | `AUTOPROGRAM` |
| Data Concierge | `pbac.dcp-automation Please Do Not Edit` |
| Submitter | `{profile name} Please Do Not Edit` |

If the Hub program shown on the DS is `AutoTest-Program` instead of `AUTOPROGRAM`, this test fails even when the study exists. Match whatever the env showed when the test last passed, or update the constant — do not guess.

---

## 6. Email notification extras

Suite: Katalon `CRDC_EmailNotifications` (not ported yet). Catalog: PBAC Permissions sheet.

BCC/CC Gmail inboxes (must exist and have SR/DS notification checkboxes on; tests do **not** EnableAllPermissions on these):

| Profile / use | Email |
|---|---|
| FedleadBcc | `pbac.fedlead@gmail.com` |
| DcpBcc | `vincentnihtestfour@gmail.com` |
| AdminBcc | `pbacmaster@gmail.com` |

Gmail OAuth tokens live in sibling Katalon `PythonFiles/CRDC/gmail/` (not Hub seed).

---

## 7. After wipe — config values that go stale

These are **not** recreated in Hub UI; they break until updated in `config/<profile>.yaml`:

| Item | Where | Notes |
|---|---|---|
| **API `ApiStudyId` UUID** | Yaml `ApiStudyId` when CRDC_API lands (Katalon QA: `bfe2cd9f-c703-4869-8712-f48f41880242`, QA2: `9d603c67-637a-403b-a6dd-4f75ddd5c99f`). Scripts read this for `createSubmission`; `dataCommons` stays `CDS`. | New env / wipe = new UUID for `autoQA - AutomationQA_API_Tests`. Paste it into the **yaml**, not the tests. Name match alone is not enough. Dev starts empty until seeded. |
| **SubmitterApiToken** | Yaml `SubmitterApiToken` | Mint a new JWT after user recreation. CLI cases **fail** (not skip) if empty. |
| **MongoUri** / **MongoDatabase** | Yaml | DocDB host/creds per env. Auxiliary TC11 and PBAC TC16/TC17 skip when empty; Data File Upload TC100 / TC102 **fail** when empty. |
| **ApiUrl** | Yaml | `{base_url}api/graphql` |
| CLI **get_temp_credential** | Hub/AWS | Not seed data. 504 here fails CRDCDH-1405 / CLI tests even when studies are correct. |

---

## 8. Suite map (what each suite needs)

| Suite | Extra seed beyond §1–4 |
|---|---|
| **CRDC_Smoke** | **Run EnableAllPermissions before Smoke** if you are not using `ci/run_suite.sh` / launcher All. TC10/TC08/TC09/TC12 need existing list rows (§5.2). GC studies. CLI temp credentials healthy. |
| **CRDC_DSFlow** | EnableAll wrap on All. CV studies clean of Submitted/Released. |
| **CRDC_DataFileUpload** | EnableAll. `autoQA` GC. CLI + temp credentials + `SubmitterApiToken`. Includes zip/unicode CLI cases. |
| **CRDC_DataValidation_Excel** | All GC validation studies. 3140 / 3839 still Katalon until ported. |
| **CRDC_SubmissionRequests** | Institutions + Submitter/Fedlead. Tests create SRs. |
| **CRDC_PBAC** | All six users. Master can edit role matrices. Unchecked suite **strips** permissions — EnableAll last on full marker. |
| **CRDC_Auxiliary** | Filters/pagination/create study (`auto_program`). |
| **CRDC_Parallel** | Same Hub fixtures; isolation-safe cases only. Do not use `ci/run_suite.sh` for this marker. |
| **CRDC_Regression** | Serial union of what is already marked. Needs every focused-suite seed except EmailNotifications. Do not run in parallel with other Hub jobs on the same env. |
| **CRDC_EmailNotifications** | Not ported. ATS study, AlternateSubmitter access, Gmail BCC mailboxes. |
| **CRDC_API** | Not ported. CDS study `autoQA - AutomationQA_API_Tests` on program **auto_program-api**. Set **`ApiStudyId`**. Refresh SubmitterApiToken. |
| **CRDC_ICDCSuite** | Marker registered; Excel 699 TC35–TC37 not yet on the marker. Same `autoQA - AutomationQA_Study` for ICDC. |
| **CRDC_CTDCSuite** | Excel 699 TC101 / TC103 / PW extra TC104. Same `autoQA - AutomationQA_Study`. DCP needs CTDC assignment + review (EnableAll wrap). Remaining Katalon CTDC cases not ported; CV + 3839 studies still needed when those land. |

---

## 9. Manual Hub order (copy/paste)

After migration:

- [ ] Institutions: 21MEDTECH LLC, 2WITECH SOLUTIONS LLC, 3-C INSTITUTE FOR SOCIAL DEVELOPMENT, **AutoTest-Institution**
- [ ] Programs: **AutoTest-Program** (filters + 3839 name), **auto_program** (TC13), **auto_program-api / AUTOPROGRAMAPI** (API), **NCTN / NCI National Clinical Trials Network** (CTDC 3839). Optional CV grouping (if you attach CV studies to them): **auto_program-cv**, **auto_program-cv-icdc**, **auto_program-cv-ctdc**, **auto_program-cv-CRDCDH-3138** — not required if those studies use AutoTest-Program.
- [ ] Recreate Hub users for Master, Admin, Fedlead, Dcp, Submitter, User, AlternateSubmitter; search tokens `pbac.{Role}-automation`; DCP/Submitter display names include **` Please Do Not Edit`**
- [ ] DCP has Data Commons GC (plus ICDC/CTDC if those suites run); Data Concierge on AutoTest-Program = DCP display name
- [ ] Submitter profile PI institution empty **or** exactly **21MEDTECH LLC** (AllFields row 2)
- [ ] **Manage Studies:** add every study in §3.1 except the two 3839 rows (3140 dbGaP `phs123456`; default study program abbreviation `AUTOPROGRAM`)
- [ ] **Approved SR only for 3839:** fill §3.3 exactly, submit, Fed Lead approve (do not seed those two via Manage Studies)
- [ ] Grant Submitter / DCP / AlternateSubmitter study access
- [ ] Run **EnableAllPermissions** (`pytest tests/SuiteSetup/test_EnableAllPermissions.py`)
- [ ] Seed one GC DS named with `auto` (Submitted or In Progress) for TC10
- [ ] Seed one Submitter SR in New/In Progress for TC12
- [ ] Seed CRDCDH-3026 Released DS for Data Explorer
- [ ] Confirm no Submitted/Released leftover on CV studies
- [ ] If running **CRDC_API** (Katalon): Manage Studies CDS study `autoQA - AutomationQA_API_Tests` (program auto_program-api, dbGaP `phs0098688`); set yaml **`ApiStudyId`** to the new UUID; mint SubmitterApiToken; grant Submitter access
- [ ] Spot-check Create DS picker: every label in §3.1 appears for Submitter

---

## 10. Failure shortcuts

| Symptom | Likely missing seed |
|---|---|
| `Study option '…' not found in dropdown` | Study missing, wrong commons, or user has no access |
| 3839: 2 Error rows; program/study name empty after validate | Study was **not** created from an approved SR with fields at approval |
| 3140 TC03 expected mismatch missing / TC01 has dbGaP errors | Hub dbGaP is not `phs123456` |
| TC10 filter expects ≥ 1 row | No DS named `auto` / wrong program / wrong submitter display name |
| TC08/TC09 filter empty | AutoTest-Program / autoQA study not Active |
| Headers: Program actual ≠ `AUTOPROGRAM` | Hub program acronym on that study |
| Headers: Data Concierge mismatch | DCP display name |
| CLI upload failed + `get_temp_credential` 504 | Env/AWS, not missing study |
| PBAC / missing nav items after PBAC suite | Re-run EnableAllPermissions |
| API createSubmission 404/400 on studyID | Yaml `ApiStudyId` stale after wipe, or blank on Dev |

---

## 11. Source files (if this checklist drifts)

Playwright:

- Create DS study strings: `src/crdc_pw/pages/data_submission_details.py` (`DS_AUTOMATION_STUDY_*`)
- PBAC DS study / institution: `src/crdc_pw/utils/pbac_helpers.py` (`ATS - AutoTest-Study`, `AutoTest-Institution`)
- Login roles: `src/crdc_pw/auth.py`, `config/*.yaml.example`
- EnableAllPermissions: `tests/SuiteSetup/test_EnableAllPermissions.py`
- List filters: `tests/AuxiliaryTests/test_TC08_*`, `test_TC09_*`, `test_TC10_*`, `test_TC12_*`
- Data Explorer seed: `tests/DataSubmissions/GC/CRDCDH-3026/`
- Suite inventory: [suite-catalog.md](suite-catalog.md)

Sibling Katalon (unported suites and original copy):

- `ENVIRONMENT_SEED_CHECKLIST.md`
- Create DS: `Scripts/CRDC/**/*.groovy` `createDataSubmission(...)`
- 3839 / 3140 / API script headers
- SR institutions: `InputFiles/CRDC/SubmissionRequest.xlsx` sheet `section-a`
- Email catalog: `PythonFiles/CRDC/gmail/README.md`
