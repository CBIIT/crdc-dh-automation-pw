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
| TC100 | `tests/DataSubmissions/GC/CRDCDH-1405/test_TC100_CRDCDH-1405_CLIInvalidFileIdFormatGC.py` | `CRDC_DataFileUpload`, `CRDC_Regression` | Done. CLI invalid `file_id`; expected TSV; Mongo `dataRecords` count 0 (skip count if URI empty). |
| TC30 | `tests/DataSubmissions/GC/CRDCDH-3027/test_TC30_CRDCDH-3027_CLIMissingArchiveManifest.py` | `CRDC_DataFileUpload`, `CRDC_Regression` | Done. `omit_archive_manifest`; expected TSV. |
| TC31 | `tests/DataSubmissions/GC/CRDCDH-3027/test_TC31_CRDCDH-3027_CLIBadArchiveManifestMd5.py` | `CRDC_DataFileUpload`, `CRDC_Regression` | Done. CLI zip + archive manifest md5 mismatch. |
| TC32 | `tests/DataSubmissions/GC/CRDCDH-3027/test_TC32_CRDCDH-3027_CLIBadArchiveManifestFileSize.py` | `CRDC_DataFileUpload`, `CRDC_Regression` | Done. Archive-manifest file size mismatch. |
| TC33 | `tests/DataSubmissions/GC/CRDCDH-3027/test_TC33_CRDCDH-3027_CLIArchiveManifestWrongColumns.py` | `CRDC_DataFileUpload`, `CRDC_Regression` | Done. Wrong archive-manifest columns. |
| TC34 | `tests/DataSubmissions/GC/CRDCDH-3027/test_TC34_CRDCDH-3027_CLIArchiveManifestMissingColumn.py` | `CRDC_DataFileUpload`, `CRDC_Regression` | Done. Missing archive-manifest column. |
| TC29 | `tests/DataSubmissions/GC/CRDCDH-3027/test_TC29_CRDCDH-3027_VerifyZipDataFileUploadViaCLI.py` | `CRDC_DataFileUpload`, `CRDC_Regression` | Done. Zip happy path; Metadata 4 + Data File 11 Uploaded; `verify_final_manifest`. Katalon was NotCompatibleOnJenkins only. |
| TC28 | `tests/DataSubmissions/GC/CRDCDH-2765/test_TC28_CRDCDH-2765_VerifyUnicodeDataFileUploadViaCLI.py` | `CRDC_DataFileUpload`, `CRDC_Regression` | Done. Unicode filenames + zip; Metadata 4 + Data File 11 Uploaded. Katalon was NotCompatibleOnJenkins only. |

The local UI Data File Upload dropdown collects all 15 cases (Katalon DFU 13 plus TC28/TC29).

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

Waves 1–5 are done. Ticket-prefixed folder names below as `tc_name`.

### Wave 1 — Suite membership and inputs (done)

- TC101 has `CRDC_Smoke`, `CRDC_DataFileUpload`, `CRDC_Regression` (Katalon membership; not DSFlow).
- Input folders copied from Katalon (no `-final.tsv`, no `.DS_Store`). `InputFiles/**/*-final.tsv` is gitignored.
- Ticket-prefixed names: `CRDCDH-675_TC11` (Katalon `TC11`; `metadata/` renamed to `Metadata/`), `CRDCDH-1228_TC12` (Katalon `TC12`), `CRDCDH-1405_TC100` / `_TC102` / `_TC107`, `CRDCDH-3027_TC30`–`TC34`. Already had `CRDCDH-697_TC13` and `CRDCDH-1405_TC101`.

### Wave 2 — Happy-path CLI (TC11, TC12) (done)

Same shape as TC101: Submitter fixture, create `New` / `both` or metadata-only, `upload_files_via_cli`, reload if Katalon does. `tc_name` `CRDCDH-675_TC11` and `CRDCDH-1228_TC12`.

- **TC11:** `datafile`, reload, `wait_for_upload_activities_no_uploading`, then `verify_upload_activities_batch_row("Metadata", 1, "Uploaded")` and `("Data File", 5, "Uploaded")`.
- **TC12:** `metadata`. Katalon does not assert Upload Activities; CLI success is the oracle (no delay).

Needs `SubmitterApiToken` and Python 3.13+ (fail, do not skip, if the token is empty — same as TC13/TC101).

### Wave 3 — CLI error oracles (TC100, TC30–TC34) (done)

Same pattern as TC13: `expect_validation_errors=True`, then `verify_cli_error_messages`. Test folder `CRDCDH-3027` (ticket), not Katalon’s `-Partial`.

- **TC100:** `CRDCDH-1405_TC100`; Mongo `dataRecords` count 0 (skip **only** that assert when `MongoUri` is empty). Playwright sets `expect_validation_errors=True` so the CLI success check does not fail before the error oracle (Katalon omitted the options map).
- **TC30:** `omit_archive_manifest=True`.
- **TC31–TC34:** DataFileUpload + Regression (TC32 was Katalon NotCompatibleOnJenkins; the Playwright CLI runner does not need that split).

### Wave 4 — Upload Activities + Mongo (both TC102 scripts) (done)

Two pytest files (Katalon reused the TC102 number):

- `test_TC102_CRDCDH-1405_CLIBatchVerificationInUIDataFiles.py`
- `test_TC102_CRDCDH-1405_CLIBatchVerificationInUIMetadata.py`

After CLI: reload, `wait_for_upload_activities_no_uploading`, then Upload Activities counts from Katalon (data files: Metadata 1 + Data File 3; metadata: Metadata 1).

Mongo: `Mongo.count_data_records(submission_id)` counts `dataRecords` by `submissionID`. Skip **only** that assert when `MongoUri` is empty (CLI + Upload Activities still run). If URI is set, a connect/query failure is a fail.

### Wave 5 — UI Upload Errors (TC107) (done)

Not CLI. Copy 887/2864: `create_data_submission(..., "metadata only", ...)`, `detail.upload_folder("CRDCDH-1405_TC107")`, Failed Metadata batch of 1, `verify_upload_errors_modal`.

### NotCompatibleOnJenkins CLI (TC28, TC29, TC32 markers) (done)

Katalon kept zip/unicode CLI off Jenkins. Playwright uses Python 3.13+, so those cases sit on `CRDC_DataFileUpload` + `CRDC_Regression`. `CRDC_NotCompatibleOnJenkins` stays in pytest.ini with no tests.

- **TC29:** `CRDCDH-3027_TC29` (Katalon folder `TC29`); Metadata 4 + Data File 11; `verify_final_manifest` (no second upload).
- **TC28:** `CRDCDH-2765_TC28` (Katalon folder `TC28`); same batch counts; no final-manifest keyword.
- **TC32:** same as TC31/TC33/TC34 (Regression, not NotCompatible).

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
| ICDC/CTDC 1405/697 CLI cases | Other Katalon suites (`CRDC_ICDCSuite`, `CRDC_CTDCSuite`) |
| Rest of DSFlow (delete, Data View, cross-val TC26/27/40, TC17, Data Explorer Mongo TC202) | Next DS slice after this suite is green |
| Submission Request remainder | Separate suite |

---

## Done when

- `pytest --collect-only -q -m CRDC_DataFileUpload` lists the **15** cases (Katalon DFU 13 plus TC28 unicode and TC29 zip). EnableAll is not a collected DataFileUpload test; CI/Katalon run it as suite setup.
- `pytest -m CRDC_DataFileUpload` on QA matches Katalon for those cases (Mongo asserts skip only when URI empty).
- [suite-catalog.md](../suite-catalog.md) Data File Upload table lists every file.
- No secrets, no CLI `-final.tsv`, no leftover `CTDC_PVGap_*` folders in the PR.
