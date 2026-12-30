# Data Submissions Flow (DSFlow) port plan

Planning map for the **remainder** of Katalon `CRDC_DSFlow.ts` in this repo. Scoreboard: [katalon-suite-port-status.md](katalon-suite-port-status.md). What collects today: [suite-catalog.md](../suite-catalog.md).

The scoreboard counts cases collected on `CRDC_DSFlow`. Track Playwright QA results and Katalon comparisons separately. Mark a wave done when its cases are on `CRDC_DSFlow` and the QA comparison with Katalon is underway.

**Cutover rule:** dual-run the suite on the same profile until it matches Katalon, then retire `CRDC_DSFlow.ts`. Not a big-bang switch.

---

## Why this suite next

Smoke, Auxiliary, PBAC, and Data File Upload are on the marker. DSFlow is the leftover **GC Hub data-submission UI** that is not CLI-error oracles (those live on Data File Upload) and not the Excel VR runner (Data Validation). The remaining cases reuse list/create, upload, validate, Data View, cross-validate, and Data Explorer pages that already exist.

**Do not treat Regression as a wave.** Every remainder case is also on Katalon `CRDC_Regression.ts`. Add `CRDC_Regression` when the case lands. Do not schedule `pytest -m CRDC_Regression` (shared-user PBAC trap; see the scoreboard).

---

## Scoreboard

Katalon `CRDC_DSFlow.ts` has **EnableAllPermissions** (suite setup, not a collected product case) plus **15** GC scripts.

Playwright **collected: 14 of 15**. Waves 3 and 4 passed Playwright QA; their Katalon QA comparisons are pending.

| Case | File | Also on (Katalon) |
|---|---|---|
| 697 TC01 headers | `CRDCDH-697/test_TC01_CRDC-VerifyDataSubmissionHeaders.py` | Smoke |
| 1163 TC16 DCP after submitted metadata | `CRDCDH-1163/test_TC16_…SubmittedMetadata.py` | Smoke |
| 1051 TC25 DCP cross-validation | `CRDCDH-1051/test_TC25_…VerifyDcpCrossValidation.py` | Smoke, DataValidation |
| 514 TC06 full history | `CRDCDH-514/test_TC06_…VerifyFullDataSubmissionHistory.py` | Smoke |
| 3026 TC201 Data Explorer metadata view | `CRDCDH-3026/test_TC201_…VerifyDataExplorerMetadataView.py` | Smoke |
| 1394 TC24 Release after Cross Validate | `CRDCDH-1394/test_TC24_…VerifyCrossValidationRelease.py` | Regression |
| 1051 TC26 ongoing-study Release dialog | `CRDCDH-1051/test_TC26_…VerifyCrossValidationReleaseMessage.py` | Regression |
| 1390 TC40 CV CSV export with issues | `CRDCDH-1390/test_TC40_…CrossValidationExportWithIssues.py` | Regression |
| 3138 TC27 CV empty table + disabled export | `CRDCDH-3138/test_TC27_…VerifyCrossValidationImprovements.py` | Regression |
| 1163 TC17 DCP after submitted data files | `CRDCDH-1163/test_TC17_…SubmittedDataFiles.py` | Regression |
| 1225 TC15 Data View and Validation Results export controls | `CRDCDH-1225/test_TC15_…DownloadSubmittedDataFromDataView.py` | Regression |
| 1804 TC14 Delete tooltips | `CRDCDH-1804/test_TC14_…VerifyDataViewDeleteRecordsTooltips.py` | Regression |
| 699 TC18 Data file node deletion | `CRDCDH-699/test_TC18_…VerifyDataFilesNodeDeletion.py` | Regression |
| 3026 TC202 Data Explorer study list vs Mongo | `CRDCDH-3026/test_TC202_VerifyDataExplorerStudyListVsMongo.py` | Regression |

**Wave 0 done:** `CRDCDH-1035/test_TC101_…` is Smoke + DataValidation + Regression (not DSFlow), matching Katalon.

**Remaining: 1 case** under [DCA-816](https://tracker.nci.nih.gov/browse/DCA-816): Wave 5 (1042 TC23, Delete Submission). Like TC202, it belongs on `CRDC_DSFlow` and `CRDC_Regression` only. Keep both serial.

EnableAll stays suite setup (`ci/run_suite.sh` / local UI wrap). Do not collect it on `CRDC_DSFlow`. The local UI wraps DSFlow All the same way as Smoke (EnableAll, suite, EnableAll restore). A single DSFlow node from the dropdown skips the wrap, same as one Smoke or PBAC case.

---

## Rules for every wave

- Keep the **TC name** in the pytest function / module. Numbered **step** comments plus a short **Flow** list in the module docstring.
- `pytestmark` from Katalon `.ts` links only. Source: `crdc-dh-automation/Test Suites/CRDC_*.ts`.
- Hub fixture is already signed in. The pytest file is the Groovy **after** `loginToCrdcOtp`. Use `switch_user` instead of logout/login.
- Pages: list/create on `DataSubmissionsListPage`; upload/validate/VR/Data View/Release/Complete/Cross Validate on `DataSubmissionDetailPage`; Data Explorer list on `DataExplorerListPage`. Do not add a barrel `data_submissions.py`.
- Do **not** port ValidationReport. Do **not** port Admin `editPbacPermissions('Dcp', 'positive')` at the start of TC24/TC26/TC27 — EnableAll / existing Dcp perms cover it (same as TC25).
- Copy InputFiles from Katalon, rename folders to `CRDCDH-{ticket}_TC{nn}` (DFU convention). Gitignore already covers `InputFiles/**/*-final.tsv`.
- Mongo: `skip_if_mongo_unset` **only** the Mongo assert (and any work that exists solely to feed it). If URI is set, connect/query failure is a hard fail. Never commit URI, PEMs, or `qa.yaml`.
- Do not paste Hub passwords or TOTP seeds.

---

## Shared environment (leftover submissions)

Several DSFlow cases **create Submitted / Released submissions** on shared QA studies. Katalon already fails fast or documents manual reject when leftovers exist.

| Study (create-dialog label) | Used by | Leftover risk |
|---|---|---|
| `autoQA - AutomationQA_CV` (`DS_AUTOMATION_STUDY_CV`) | TC25 (done), **TC26**, **TC40** | Submitted/Released in this study poisons Release dialogs and CV |
| `autoQA - AutomationQA_CV-CRDCDH-3138` | **TC27** (done) | Dedicated CV study; leftover guard at start |
| `autoQA - AutomationQA_Study` (`DS_AUTOMATION_STUDY_CREATE`) | **TC23**, **TC14**, **TC18** | TC23 **completes** a New submission then a Delete submission; leftover Released blocks the next TC23 |
| `ATS - AutoTest-Study` (`AUTOMATION_STUDY_DS`) | TC16 (done), **TC17** (done), **TC15** (Katalon `Pbac.createDataSubmission`) | Lower; unique program.tsv on TC16/TC17 |

**List leftover guard (in as of Wave 1a):** `fail_if_submitted_or_released_exist_for_study(token)` — filter Status `Submitted, Released` and Study/dbGaP token, fail if any row, then reset filters. Katalon `DataSubmissionsList.failIfSubmittedOrReleasedExistForStudy`. List `apply_filters` already accepts comma-separated status. TC26 uses token `AutomationQA_CV`; TC27 uses `AutomationQA_CV-CRDCDH-3138`; Wave 5 uses `AutomationQA_Study`.

Cleanup that Katalon already does and Playwright should keep: **Reject** leftover Submitted DS at the end of TC25/TC26/TC40/TC27 so the next run can start.

---

## What already exists (reuse first)

| Need | Where |
|---|---|
| Create New / **Delete** / metadata only / both | `DataSubmissionsListPage.create_data_submission` (`sub_type="delete"` already clicks Delete) |
| Upload folder / one TSV / CLI data files | `upload_folder`, `upload_metadata_file`, `cli_uploader.upload_files_via_cli` |
| Unique `program.tsv` | `prepare_unique_program_tsv` |
| Validate / submit / reject | `click_validate`, `click_submit_for_review`, reject locators (TC25) |
| Cross Validate + wait | `cross_validate_button` + `expect(…).to_be_enabled(timeout=300_000)` (TC25); `click_cross_validate` |
| Validation Type Both | `validation_type_both_radio`; `select_validation_type_both` (180s, 10s stable) |
| Release / Complete | `click_release`, `confirm_release_button`, `complete()` (wait Completed) |
| CV table vs expected TSV | `read_cross_validation_rows_for_peer`, `diff_cross_validation_rows` (TC25) |
| VR export download + filename | `export_validation_results_and_verify_filename` (1035) — VR timestamp names; not the CV helper |
| CV export controls + CSV vs UI | `verify_cross_validation_export_controls`, `export_cross_validation_csv_and_verify` (Wave 1b; TC27 uses `enabled=False`) |
| Data View select-all / delete / empty | Aux TC02 / TC05 and DSFlow TC18 on the detail page |
| Data View and VR export controls / Delete tooltips | TC15 checks pagination, export counts and tooltips; TC14 checks `data_view_delete_tooltip` for records and files |
| Tooltips | `verify_tooltip_on_hover` in `ui_helpers` |
| Data Explorer list read | `DataExplorerListPage.read_table_rows` for one page; `read_all_study_rows` for the full list |
| Mongo queries | `Mongo.find_one`, `count`, `aggregate`, `skip_if_mongo_unset` |
| Wait Uploading gone | `wait_for_upload_activities_no_uploading` (`stable_ms` for Both; default 0 for DFU CLI) |

**Wave 5 gap:** poll `Mongo.find_one` for TC23 Deleted status (Katalon `waitForRecordFromDataFile`, 60s).

---

## Cases by wave (Katalon intent)

Katalon scripts: `Scripts/CRDC/DataSubmissions/GC/…`. Inputs: `InputFiles/CRDC/MetadataData/`.

### 1394 TC24 — Release enabled only after Cross Validate — **ported (Wave 1a)**

Dcp (after Katalon’s Admin permission step, which we skip) creates one New GC **metadata-only** on ATS via `Pbac.createDataSubmission`, uploads a **unique** `program.tsv`, validates, submits. Assert **Release disabled**. Cross Validate. Assert **Release enabled**.

No second submission. No leftover study if the unique acronym is new. Simplest Release/CV case.

### 1051 TC26 — Release dialog when another DS is ongoing — **ported (Wave 1a)**

Dcp creates **two** New metadata-only DS on `AutomationQA_CV`, both upload Katalon folder `TC26` (same `program_acronym`). DS1 stays **In Progress**. DS2 validate + submit. Click Release: Confirm Release and Cancel visible; dialog text is the **ongoing study** copy (`There are other data submissions for the same study currently ongoing…`). Cancel the dialog path is display-only. **Reject DS2** so the next run can start.

Katalon note: leftover **Submitted** DS for `auto_program-cv` breaks this. Use the leftover guard (study token `AutomationQA_CV`) and always reject at the end.

Does **not** run Cross Validate. Different message than a first-release-of-study dialog.

### 1390 TC40 — Cross Validation CSV export (with issues) — **ported (Wave 1b)**

Same shape as **TC25**: Submitter creates two metadata-only DS on `AutomationQA_CV`, uploads the **TC25** pack into both, validate + submit each. Dcp opens DS2, Cross Validate, CV tab.

Then **export**, not the TC25 TSV row contract (Katalon comments say required conflicts, not a full row-count vs expected TSV):

- Two Export toolbar controls (`verifyElementCount` = 2)
- Enabled; tooltip `Export all cross validation issues to a CSV file`
- Download filename prefix = submission name (aria-label if truncated)
- CSV data row count matches the CV **table** row count

Reject both DS (same as TC25). Reuse `CRDCDH-1051_TC25` inputs; do not duplicate the pack as TC40 unless Katalon diverges.

### 3138 TC27 — CV improvements + export with **no** issues — **ported (Wave 1c)**

Dedicated study `autoQA - AutomationQA_CV-CRDCDH-3138`. Katalon also merged former 1390 “export with no issues”.

1. Fail if Submitted/Released already exist for that study.
2. Dcp: DS A — upload `TC27`, validate, submit, **Release** (confirm). Capture id.
3. DS B — same pack, validate, submit, Cross Validate. Capture id.
4. Open A, **Complete**.
5. Open B: Release **disabled**; Validate; CV tab shows `No cross-validation issues found`; two Export buttons **disabled**, same tooltip as TC40; then Release **enabled**.
6. Reject B.

Program acronym in the TSV is `CDS-CRDCDH3138` (not the shared CV program). Heaviest CV case; needs Release + Complete + empty-table export.

### 1163 TC17 — DCP validation controls after submitted **data files** — **ported (Wave 2)**

Clone of ported **TC16**, but:

- Create `New` / **`both`** / GC / `ATS - AutoTest-Study`
- Unique `program.tsv` **and** CLI data files from Katalon `TC17/DataFiles`
- `selectValidationTypeBoth` (wait until no Upload Activities row is Uploading) + Validation Target All
- Submit; Dcp opens by id
- Assert status Submitted, Validate enabled, Validation Type **Both** selected, Target All selected, New Uploaded Data **not** selected

Needs a Both radio on the detail page (TC16 only has Metadata). CLI path is the DFU uploader.

### 1225 TC15 — Data View / VR export controls — **ported (Wave 3)**

Submitter: `Pbac.createDataSubmission` (New, metadata only, GC, ATS). Open Data View: pagination toolbar visible; **two** Data View export buttons; tooltip `Export submitted metadata for selected node type`. Open Validation Results: two VR export buttons; hover tooltip `Export filtered validation issues to Excel`.

**Does not download** Data View metadata and does not upload files. Checks the Data View export `aria-label` and hovers over the VR export control.

### 1804 TC14 — Data View delete-button tooltip (records vs data files) — **ported (Wave 3)**

Submitter: New / **both** / GC / `AutomationQA_Study`. Upload PBAC `participant.tsv`. Data View: delete-button tooltip `Delete all the selected records from this data submission`. CLI upload Katalon `TC18` **datafile**. Data View again: tooltip `Delete all the selected data files from this data submission`.

Does not actually delete. Shares the TC18 data-file pack with TC18.

### 699 TC18 — Delete **data file** node from Data View — **ported (Wave 3)**

Submitter: New / both / GC / `AutomationQA_Study`. CLI `TC18` datafile. `deleteNodeFromDataView('data file')` — Data View, node type **data file**, select all, Delete, confirm, wait up to 120s.

Playwright checks that rows exist before deleting, then calls `verify_data_view_empty("data file")` after deletion completes.

### 1042 TC23 — Delete **submission** (New then Delete type) + Mongo `release`

Longest DSFlow case. Shared study `AutomationQA_Study`. Katalon fails the run if Submitted/Released already exist.

1. Submitter: New metadata-only, upload `CRDCDH-1042`, Both/Data Files radios **disabled**, status In Progress, validate, submit. Capture **target** submission id. Both type radios disabled is a New metadata-only check (same idea as TC01 headers).
2. Dcp: open target, **Release** (cross-val confirm), **Complete**.
3. Submitter: create **`delete`** metadata-only on the same study, upload `CRDCDH-1042-2`, In Progress, validate, **Submit disabled** until VR is clean enough — Katalon then `verifyValidationResultsVsExpectedForTC('CRDCDH-1042-2')`, **delete diagnosis node** from Data View, submit. Capture delete-submission id.
4. Dcp: Release the delete submission. **Before Complete:** Mongo `release` collection, query `{status: Released, submissionID: <target id>, nodeID: d1042_cons_1}` must return a doc. Complete. Poll until `{status: Deleted, … same ids}` (60s).

Mongo is on collection **`release`**, not `dataRecords`. Skip **only** those two Mongo asserts when URI is empty; the UI flow should still run if we can Complete without the oracle. Prefer: skip the whole Mongo block, still Release+Complete, log that Deleted was not polled.

Destructive. One leftover Released DS on this study blocks the next run — leftover guard at the start is mandatory.

### 3026 TC202 — Data Explorer list vs Mongo release aggregate — **ported (Wave 4)**

Admin. Open Data Explorer **list** (not the study view). Katalon `verifyDataExplorerStudyListMatchesMongo`:

- Aggregate `release` with pipeline key `ReleaseStudies` (Excel `MongoQueries.xlsx` sheet Pipelines). Match `nodeType: study`, status in Released/Deleted, `dataCommons` in **CDS, CTDC, ICDC** (not GC). Group by `studyID`, lookup `approvedStudies`, project `studyName` + `studyAbbreviation`.
- UI: table total; if total > 20, rows-per-page 50; paginate; compare **set** of `(studyName, studyAbbreviation)` — count and pairs, no extras.

`RELEASE_STUDIES` in `mongo.py` mirrors the Excel pipeline without reading the workbook at runtime. Skip if the Mongo URI or database is empty; fail on query errors. Unlike TC201, this test does not filter for `automation_CompletedStudy`.

---

## Waves

Do **Wave 0** with Wave 1a (one-line marker fix). Waves 2 and 3 do not depend on Wave 1. Wave 5 depends on Wave 1 Release/Complete plus the leftover helper. Wave 4 Mongo aggregate can land before Wave 5.

### Wave 0 — Membership — **done**

- 1035 TC101: markers = Smoke + DataValidation + Regression (drop DSFlow).

### Wave 1 — Cross-validation remainder (4 cases)

Shared: Dcp (or Submitter→Dcp), `AutomationQA_CV` / dedicated 3138 study, Release chrome, reject cleanup.

| Part | Cases | Why this slice |
|---|---|---|
| **1a — done** | TC24, TC26 | Release disabled→enabled (unique program); ongoing-study dialog + reject. Leftover guard on the list page. |
| **1b — done** | TC40 | TC25 clone + CV export download. Reuse 1035 download pattern. |
| **1c — done** | TC27 | Released→Completed, empty CV table, export **disabled**. Reuse leftover guard. |

1a can land without export helpers. 1b/1c share export locators (enabled vs disabled). 1c needs Complete.

**Inputs to copy:** `TC26/` → `CRDCDH-1051_TC26/`; `TC27/` → `CRDCDH-3138_TC27/`. TC40 uses existing `CRDCDH-1051_TC25/`.

### Wave 2 — TC17 (TC16 + CLI both) — **done**

One case. Validation Type Both. Copy `TC17/DataFiles` → `CRDCDH-1163_TC17/DataFiles`. `require_submitter_token` like other CLI happy paths.

### Wave 3 — Data View controls and data file deletion — **implemented; Playwright QA passed**

[DCA-808](https://tracker.nci.nih.gov/browse/DCA-808) merged in [PR #95](https://github.com/CBIIT/crdc-dh-automation-pw/pull/95). The Katalon QA comparison is pending. All three cases collect on DSFlow and Regression; only TC15 also runs on Parallel.

| Case | New UI | Inputs |
|---|---|---|
| TC15 | Data View + VR export counts/tooltips | none |
| TC14 | Delete-button tooltip twice | PBAC `participant.tsv` (already in repo); `TC18/DataFiles` |
| TC18 | Node type `data file` + delete-all | same `TC18` pack → `CRDCDH-699_TC18/DataFiles` |

TC14 and TC18 share the `CRDCDH-699_TC18/DataFiles/` inputs.

### Wave 4 — TC202 Data Explorer Mongo (read-only) — **Playwright QA passed**

Run `CRDC_PROFILE=qa pytest -m CRDC_DSFlow -k TC202` as Admin with MongoDB configured. Compare the result with Katalon TC202 on the same profile. No Hub writes.

### Wave 5 — TC23 Delete submission

Depends on leftover guard (1a), Release+Complete (1a/1c), Data View delete-node (Wave 3 / Aux TC02), VR-vs-expected (already on detail page), Mongo `release` find + poll. Copy the current `CRDCDH-1042/` and `CRDCDH-1042-2/` fixtures from Katalon. Keep the isolated `d1042_*` IDs from [DCA-696](https://tracker.nci.nih.gov/browse/DCA-696) so deletion does not affect the Data Explorer seed.

---

## Suggested order

Use separate PRs under [DCA-816](https://tracker.nci.nih.gov/browse/DCA-816). Start with Wave 4 to verify the read-only study list comparison, then port Wave 5's New → Delete workflow. Neither port depends on the other, but run them separately on the same QA profile: TC23 changes release data while TC202 needs a stable list across pages and the Mongo query.

Local check after a wave: `pytest -m CRDC_DSFlow -k '<TC>'` then `bash ci/run_suite.sh CRDC_DSFlow` when the remainder is in (EnableAll sandwich, serial).

---

## Page / util work by wave

| Wave | Add |
|---|---|
| 1a — done | Release dialog properties; leftover guard on the list page |
| 1b — done | CV export: count 2, enabled, tooltip, download name, CSV rows vs table |
| 1c — done | Complete wait-for-status; empty CV body text; export **disabled** path of 1b helpers |
| 2 — done | `validation_type_both_radio`; `select_validation_type_both` (180s wait, 10s stable, native click) |
| 3 — implemented | Data View and VR export controls, Delete tooltips and data file deletion verification |
| 4 — implemented | `Mongo.aggregate`, `RELEASE_STUDIES`, `DataExplorerListPage.read_all_study_rows`, `diff_study_list` |
| 5 | Mongo find on `release` + wait-until; wire leftover guard on `AutomationQA_Study` |

---

## Out of scope

- Data Validation UI leftovers (1032 Data View, 3140 dbGaP, 887 TC102, …) — next suite after DSFlow.
- ICDC/CTDC DSFlow-like CLI/CV cases — those suites, after GC.
- Email / API.
- Running `CRDC_Regression` as a job.
- ValidationReport HTML.
- Changing TC25 behavior except as a helper TC40 calls.

---

## How to refresh this file

1. Diff Katalon `Test Suites/CRDC_DSFlow.ts` `<testCaseId>` vs `pytest --collect-only -q -m CRDC_DSFlow`.
2. Add each remaining case to the collected count when it is on **DSFlow + Regression**. Record Playwright QA and Katalon comparison results separately.
3. Keep Wave 0’s 1035 marker fix: that file must **not** appear in the DSFlow collect list.
