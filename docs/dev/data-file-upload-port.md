# CRDC_DataFileUpload — Playwright port plan

Behavior-preserving port of Katalon `Test Suites/CRDC_DataFileUpload.ts` into this repo. Cutover only after `pytest -m CRDC_DataFileUpload` matches that suite on the same profile (QA). Dual-run; do not retire the Katalon suite until then.

This is the next Data Submissions slice after Smoke (which already includes 1405 TC101). DSFlow remainder and Submission Requests stay later.

**Katalon source:** `crdc-dh-automation/Test Suites/CRDC_DataFileUpload.ts` and `Scripts/CRDC/DataSubmissions/GC/`.

**Run when ported:** `pytest -m CRDC_DataFileUpload` (local UI dropdown: Data File Upload). Serial is optional; these cases do not edit PBAC.

---

## What Katalon runs

Suite setup **EnableAllPermissions**, then 13 GC cases. All login as **Submitter**, create a **New** GC submission on `autoQA - AutomationQA_Study` (`DS_AUTOMATION_STUDY_CREATE`), then CLI or UI upload.

| Order | Katalon case | Intent |
|---|---|---|
| setup | EnableAllPermissions | Master restore (same as other Katalon suites) |
| TC11 | CRDCDH-675 data file CLI | Happy-path CLI data files; Upload Activities Metadata 1 Uploaded + Data File 5 Uploaded |
| TC12 | CRDCDH-1228 metadata CLI | Happy-path CLI metadata; Katalon has no Upload Activities assert after |
| TC13 | CRDCDH-697 size/md5 mismatch | CLI `expect_validation_errors`; per-file errors vs `expected/*.tsv` |
| TC100 | CRDCDH-1405 invalid file_id | CLI errors for bad `file_id`; Mongo `dataRecords` count 0 |
| TC101 | CRDCDH-1405 no file_id | Final manifest has DRS ids; second upload same ids |
| TC102 | CRDCDH-1405 batches (data files) | CLI data files; Upload Activities Metadata 1 + Data File 3 Uploaded; Mongo records exist |
| TC102 | CRDCDH-1405 batches (metadata) | CLI metadata; Upload Activities Metadata 1 Uploaded; Mongo records exist |
| TC107 | CRDCDH-1405 Upload Errors modal | **UI** `uploadFolder` of invalid metadata (not CLI); Failed batch + modal vs `expected/*.tsv` |
| TC31 | CRDCDH-3027 bad archive md5 | CLI zip + archive manifest; `expect_validation_errors` |
| TC32 | CRDCDH-3027 bad archive size | same pattern |
| TC33 | CRDCDH-3027 archive wrong columns | same pattern |
| TC34 | CRDCDH-3027 archive missing column | same pattern |
| TC30 | CRDCDH-3027 missing archive manifest | CLI `expect_validation_errors` + `omit_archive_manifest` |

Katalon also calls `ValidationReport.generateValidationReport` on several 1405/3027 scripts. Playwright omits that (same as existing DS ports).

---

## What Playwright has today

| Case | File | Marker today | Gap |
|---|---|---|---|
| TC11 | `tests/DataSubmissions/GC/CRDCDH-675/test_TC11_CRDCDH-675_VerifyDataFileUploadViaCLI.py` | `CRDC_DataFileUpload`, `CRDC_Regression` | Done. CLI data files; Upload Activities Metadata 1 + Data File 5 Uploaded. |
| TC12 | `tests/DataSubmissions/GC/CRDCDH-1228/test_TC12_CRDCDH-1228_VerifyMetadataUploadViaCLI.py` | `CRDC_DataFileUpload`, `CRDC_Regression` | Done. CLI metadata; no Upload Activities assert (Katalon has none). |
| TC13 | `tests/DataSubmissions/GC/CRDCDH-697/test_TC13_CRDCDH-697_VerifyDataFileSizeAndMd5Mismatch.py` | `CRDC_DataFileUpload`, `CRDC_Regression` | Done. CLI errors look red in the local UI log; pytest still passes. |
| TC101 | `tests/DataSubmissions/GC/CRDCDH-1405/test_TC101_CRDCDH-1405_CLINoFileIdVerifyFinalManifest.py` | `CRDC_Smoke`, `CRDC_DataFileUpload`, `CRDC_Regression` | Done. Matches Katalon (not DSFlow). |
| TC102 data files | `tests/DataSubmissions/GC/CRDCDH-1405/test_TC102_CRDCDH-1405_CLIBatchVerificationInUIDataFiles.py` | `CRDC_DataFileUpload`, `CRDC_Regression` | Done. Metadata 1 + Data File 3 Uploaded; Mongo `dataRecords` count > 0 (skip count if URI empty). |
| TC102 metadata | `tests/DataSubmissions/GC/CRDCDH-1405/test_TC102_CRDCDH-1405_CLIBatchVerificationInUIMetadata.py` | `CRDC_DataFileUpload`, `CRDC_Regression` | Done. Metadata 1 Uploaded; same Mongo skip/assert. |
| TC107 | `tests/DataSubmissions/GC/CRDCDH-1405/test_TC107_CRDCDH-1405_UploadActivitiesBatchErrorsGC.py` | `CRDC_DataFileUpload`, `CRDC_Regression` | Done. UI folder upload; Metadata 1 Failed; Upload Errors modal vs expected TSV. |

The local UI Data File Upload dropdown collects TC11, TC12, TC13, TC101, both TC102, and TC107 until the other files carry the marker.

**Helpers already in this repo (prefer these; do not reimplement CLI/Excel logic):**

| Need | Where |
|---|---|
| Create New GC submission | `DataSubmissionsListPage.create_data_submission` |
| CLI upload | `pages/cli_uploader.py` `upload_files_via_cli` (`datafile` / `metadata`, `expect_validation_errors`, `omit_archive_manifest`) |
| CLI per-file errors | `utils/cli_verifications.py` `verify_cli_error_messages` |
| Final manifest + deterministic ids | `verify_final_manifest`, `verify_final_manifest_deterministic` |
| UI folder upload | `DataSubmissionDetailPage.upload_folder` |
| Upload Activities row | `verify_upload_activities_batch_row` |
| CLI after-upload wait | `wait_for_upload_activities_no_uploading` (120s; reload first) |
| Upload Errors modal | `verify_upload_errors_modal` |
| DocumentDB skip/count | `utils/mongo.py` `skip_if_mongo_unset`, `Mongo.count`, `Mongo.count_data_records` (`dataRecords` by `submissionID`) |

---

## Waves

Waves 1, 2, 4, and 5 are done. Wave 3 (CLI error oracles) is next. Ticket-prefixed folder names below as `tc_name`.

### Wave 1 — Suite membership and inputs (done)

- TC101 has `CRDC_Smoke`, `CRDC_DataFileUpload`, `CRDC_Regression` (Katalon membership; not DSFlow).
- Input folders copied from Katalon (no `-final.tsv`, no `.DS_Store`). `InputFiles/**/*-final.tsv` is gitignored.
- Ticket-prefixed names: `CRDCDH-675_TC11` (Katalon `TC11`; `metadata/` renamed to `Metadata/`), `CRDCDH-1228_TC12` (Katalon `TC12`), `CRDCDH-1405_TC100` / `_TC102` / `_TC107`, `CRDCDH-3027_TC30`–`TC34`. Already had `CRDCDH-697_TC13` and `CRDCDH-1405_TC101`.

### Wave 2 — Happy-path CLI (TC11, TC12) (done)

Same shape as TC101: Submitter fixture, create `New` / `both` or metadata-only, `upload_files_via_cli`, reload if Katalon does. `tc_name` `CRDCDH-675_TC11` and `CRDCDH-1228_TC12`.

- **TC11:** `datafile`, reload, `wait_for_upload_activities_no_uploading`, then `verify_upload_activities_batch_row("Metadata", 1, "Uploaded")` and `("Data File", 5, "Uploaded")`.
- **TC12:** `metadata`. Katalon does not assert Upload Activities; CLI success is the oracle (no delay).

Needs `SubmitterApiToken` and Python 3.13+ (fail, do not skip, if the token is empty — same as TC13/TC101).

### Wave 3 — CLI error oracles (TC100, TC30–TC34)

Same pattern as TC13: `expect_validation_errors=True`, then `verify_cli_error_messages`. TC30 also `omit_archive_manifest=True` (already supported).

- Put tests under `tests/DataSubmissions/GC/CRDCDH-1405/` and `…/CRDCDH-3027/` (or `CRDCDH-3027-Partial` to match Katalon).
- Markers: `CRDC_DataFileUpload` and `CRDC_Regression` if the Katalon case is also on Regression (697 TC13 is; check each 1405/3027 link). TC32 is DataFileUpload + `CRDC_NotCompatibleOnJenkins` (not Regression).
- Expected TSVs live under `InputFiles/CRDC/MetadataData/<tc>/expected/`.
- TC100 Mongo count 0: use `Mongo.count_data_records` from Wave 4. Skip **only** that assert when `MongoUri` is empty (CLI error oracle still runs).

### Wave 4 — Upload Activities + Mongo (both TC102 scripts) (done)

Two pytest files (Katalon reused the TC102 number):

- `test_TC102_CRDCDH-1405_CLIBatchVerificationInUIDataFiles.py`
- `test_TC102_CRDCDH-1405_CLIBatchVerificationInUIMetadata.py`

After CLI: reload, `wait_for_upload_activities_no_uploading`, then Upload Activities counts from Katalon (data files: Metadata 1 + Data File 3; metadata: Metadata 1).

Mongo: `Mongo.count_data_records(submission_id)` counts `dataRecords` by `submissionID`. Skip **only** that assert when `MongoUri` is empty (CLI + Upload Activities still run). If URI is set, a connect/query failure is a fail. TC100 count 0 waits until Wave 3 ports that file.

### Wave 5 — UI Upload Errors (TC107) (done)

Not CLI. Copy 887/2864: `create_data_submission(..., "metadata only", ...)`, `detail.upload_folder("CRDCDH-1405_TC107")`, Failed Metadata batch of 1, `verify_upload_errors_modal`.

---

## Conventions

- One Groovy script → one pytest file under `tests/DataSubmissions/GC/<ticket>/`. First line of the test module: Katalon test case path.
- `pytestmark` includes `CRDC_DataFileUpload`. Add `CRDC_Smoke` / `CRDC_DSFlow` / `CRDC_Regression` only when Katalon links that case in those suites (TC101: Smoke, DataFileUpload, Regression — not DSFlow).
- Fixture `hub` parametrized `Submitter`. Do not paste login.
- Do not port `generateValidationReport`.
- CLI work dirs stay temp; InputFiles are read-only (existing `upload_files_via_cli` copies the manifest).
- Local UI does **not** wrap Data File Upload with EnableAll (only Smoke and PBAC). These cases do not edit permissions. `bash ci/run_suite.sh CRDC_DataFileUpload` still runs EnableAll before the suite. Leave UI wrap as-is unless a case starts failing on unchecked boxes.

---

## Out of scope (this suite)

| Item | Why |
|---|---|
| CRDCDH-3027 TC29 zip happy path | Katalon `CRDC_NotCompatibleOnJenkins`, not DataFileUpload |
| ICDC/CTDC 1405/697 CLI cases | Other Katalon suites (`CRDC_ICDCSuite`, `CRDC_CTDCSuite`) |
| Rest of DSFlow (delete, Data View, cross-val TC26/27/40, TC17, Data Explorer Mongo TC202) | Next DS slice after this suite is green |
| Submission Request remainder | Separate suite |

---

## Done when

- `pytest --collect-only -q -m CRDC_DataFileUpload` lists the 13 cases (TC11, TC12, TC13, TC100, TC101, two TC102, TC107, TC30–TC34). EnableAll is not a collected DataFileUpload test; CI/Katalon run it as suite setup.
- `pytest -m CRDC_DataFileUpload` on QA matches Katalon for those cases (Mongo asserts skip only when URI empty).
- [suite-catalog.md](../suite-catalog.md) Data File Upload table lists every file.
- No secrets, no CLI `-final.tsv`, no leftover `CTDC_PVGap_*` folders in the PR.
