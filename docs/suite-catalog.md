# Suite catalog

Inventory of **live Hub tests in this repo today**, grouped by pytest marker (same names as Katalon `Test Suites/CRDC_*.ts`). A case can sit in more than one suite (TC08 is Auxiliary **and** Smoke).

Katalon suite-by-suite done vs remaining (planning): [dev/katalon-suite-port-status.md](dev/katalon-suite-port-status.md). After a Hub DB wipe: [environment-seed-checklist.md](environment-seed-checklist.md).

**Source of truth for counts:** `pytest --collect-only -q -m <marker>`. This file is a map; update it when you add or retire a case.

From Cursor, prefix live runs with `env -u PLAYWRIGHT_BROWSERS_PATH` so Chromium is the Playwright install, not Cursor’s. After `source .venv/bin/activate` you can drop `.venv/bin/python -m`.

```bash
env -u PLAYWRIGHT_BROWSERS_PATH .venv/bin/python -m pytest --collect-only -q -m CRDC_Auxiliary
```

CI-style (EnableAll before and after, serial, no traces): `bash ci/run_suite.sh <marker>` — see [ci/README.md](../ci/README.md). Local UI (pick profile + suite, live log): `pip install -e ".[ui]"` then `python launcher.py`.

---

## Commands (all suites that collect something)

| Suite marker | Command | Serial? |
|---|---|---|
| Unit (no Hub) | `pytest tests/unit -m unit` | n/a |
| `CRDC_Auxiliary` | `pytest -m CRDC_Auxiliary` | yes if you include Admin writes; headed: `--headed` |
| `CRDC_Smoke` | `pytest -m CRDC_Smoke` | **yes** (includes PBAC TC09) |
| `CRDC_Parallel` | `pytest -m CRDC_Parallel -n 4 --dist loadfile` | no (`-n 4`; PW-only extra, not a Katalon suite). Do not use `ci/run_suite.sh` |
| Serial remainder | `pytest -m 'not unit and not CRDC_Parallel'` | **yes** (PBAC, leftover Submit/Release, Excel, list chrome). EnableAll wrap; no `-n` |
| `CRDC_PBAC` | `pytest -m CRDC_PBAC` | **yes**, no `-n` |
| `CRDC_DSFlow` | `pytest -m CRDC_DSFlow` | optional |
| `CRDC_DataFileUpload` | `pytest -m CRDC_DataFileUpload` | optional |
| `CRDC_DataValidation` | `pytest -m CRDC_DataValidation` | optional |
| `CRDC_DataValidation_Excel` | `pytest tests/DataValidation -m CRDC_DataValidation_Excel` | yes (shared study; `-n` mixed VR) |
| `CRDC_SubmissionRequests` | `pytest -m CRDC_SubmissionRequests` | optional |
| `CRDC_Regression` | `pytest -m CRDC_Regression` | **yes** (includes PBAC) |
| `CRDC_CTDCSuite` | `pytest -m CRDC_CTDCSuite` | **yes** (shared `autoQA` study; EnableAll wrap in `ci/run_suite.sh` / launcher) |

One file: `pytest tests/AuxiliaryTests/test_TC08_ManageStudiesListAndFilter.py`. One Excel case: `pytest tests/DataValidation -m CRDC_DataValidation_Excel -k TC08`.

Markers with **no tests yet:** `CRDC_EmailNotifications`, `CRDC_API`, `CRDC_ICDCSuite`, `CRDC_DebugSuite`.

---

## `CRDC_Auxiliary`

`tests/AuxiliaryTests/`. Numbered TCs at this level; ticketed cases under `CRDCDH-3913/`, `CRDCDH-4006/`, `CRDCDH-4027/`. Katalon `CRDC_Auxiliary.ts` plus PW-only extras.

```bash
pytest -m CRDC_Auxiliary
pytest -m CRDC_Auxiliary --headed
pytest tests/AuxiliaryTests/CRDCDH-3913 tests/AuxiliaryTests/CRDCDH-4006 tests/AuxiliaryTests/CRDCDH-4027
```

| File | Katalon / notes | Also on |
|---|---|---|
| `test_TC03_DSTableSortingVerification.py` | TC03 table sort | Smoke |
| `test_TC04_DSPaginationVerification.py` | TC04 pagination | Smoke |
| `test_TC02_DeleteNodeFromDataView.py` | TC02 Data View delete node | |
| `test_TC05_DeleteRowsFromDataView.py` | TC05 Data View delete rows | |
| `test_TC08_ManageStudiesListAndFilter.py` | TC08 studies list | Smoke |
| `test_TC09_ManageProgramsListAndFilter.py` | TC09 programs list | Smoke |
| `test_TC10_DataSubmissionsListAndFilter.py` | TC10 DS list | Smoke |
| `test_TC12_SubmissionRequestsListAndFilter.py` | TC12 SR list | Smoke |
| `CRDCDH-3913/test_TC01_CRDCDH-3913_ManageStudiesCsvExport.py` | CRDCDH-3913 studies CSV | |
| `test_TC11_MongoDBQuerySubmissions.py` | TC11 rewritten: create DS, query `submissions`. **Skips** if `MongoUri` empty | |
| `test_TC13_TC14_CreateAndEditStudy.py` | TC13+TC14 combined | |
| `test_TC15_TC16_CreateAndEditProgram.py` | TC15+TC16 combined | |
| `test_TC18_LoginAllRolesAndSwitchUser.py` | six roles (parametrized) | |
| `CRDCDH-4006/test_TC_CRDCDH-4006_ReleaseNotesPage.py` | PW-only Release Notes | |
| `CRDCDH-4027/test_TC_CRDCDH-4027_SdmIntegration.py` | PW-only SDM | |
| `CRDCDH-4027/test_TC_CRDCDH-4027_SdmCreateAndValidate.py` | PW-only SDM | |
| `CRDCDH-4027/test_TC_CRDCDH-4027_SdmDataExplorer.py` | PW-only SDM (may skip until seed) | |

---

## `CRDC_Smoke`

All 20 cases linked in Katalon `CRDC_Smoke.ts`. Serial because of PBAC TC09.

```bash
pytest -m CRDC_Smoke
```

Smoke includes PBAC TC09 plus Submit/Release cases (TC16, TC25, TC06) and three Excel VR workbooks. Do not run it with `-n`. Isolation-safe overlap lives on `CRDC_Parallel`.

| Case | File / stem | Also on |
|---|---|---|
| TC10 DS list | `tests/AuxiliaryTests/test_TC10_DataSubmissionsListAndFilter.py` | Auxiliary |
| TC12 SR list | `tests/AuxiliaryTests/test_TC12_SubmissionRequestsListAndFilter.py` | Auxiliary |
| TC08 studies | `tests/AuxiliaryTests/test_TC08_ManageStudiesListAndFilter.py` | Auxiliary |
| TC09 programs | `tests/AuxiliaryTests/test_TC09_ManageProgramsListAndFilter.py` | Auxiliary |
| TC03 sort | `tests/AuxiliaryTests/test_TC03_DSTableSortingVerification.py` | Auxiliary |
| TC04 pagination | `tests/AuxiliaryTests/test_TC04_DSPaginationVerification.py` | Auxiliary |
| CRDCDH-332 TC01 All Fields | `tests/SubmissionRequest/CRDCDH-332/test_TC01_CRDC_Submission_Request-AllFields.py` | SubmissionRequests |
| PBAC TC09 Submitter checked | `tests/Pbac/test_TC09_CRDC-PbacCheckedPermissions-Submitter.py` | PBAC, Regression |
| CRDCDH-697 TC01 headers | `tests/DataSubmissions/GC/CRDCDH-697/test_TC01_CRDC-VerifyDataSubmissionHeaders.py` | DSFlow |
| CRDCDH-1163 TC16 DCP after submit | `tests/DataSubmissions/GC/CRDCDH-1163/test_TC16_CRDCDH-1163_DCPValidationAfterSubmissionSubmittedMetadata.py` | DSFlow |
| CRDCDH-1051 TC25 cross validation | `tests/DataSubmissions/GC/CRDCDH-1051/test_TC25_CRDCDH-1051_VerifyDcpCrossValidation.py` | DSFlow, DataValidation |
| CRDCDH-514 TC06 history | `tests/DataSubmissions/GC/CRDCDH-514/test_TC06_CRDCDH-514_VerifyFullDataSubmissionHistory.py` | DSFlow |
| CRDCDH-1035 TC101 VR export | `tests/DataSubmissions/GC/CRDCDH-1035/test_TC101_CRDCDH-1035_VerifyValidationResultsExportAllRoles.py` | DataValidation, Regression |
| CRDCDH-887 TC101 batch errors | `tests/DataSubmissions/GC/CRDCDH-887/test_TC101_CRDCDH-887_ColumnRequiredBatchErrors.py` | DataValidation, Regression |
| CRDCDH-2864 TC102 composite id | `tests/DataSubmissions/GC/CRDCDH-2864/test_TC102_CRDCDH-2864_BatchErrorsCompositeIdRequiredProperty.py` | DataValidation, Regression |
| CRDCDH-1405 TC101 CLI final manifest | `tests/DataSubmissions/GC/CRDCDH-1405/test_TC101_CRDCDH-1405_CLINoFileIdVerifyFinalManifest.py` | DataFileUpload, Regression |
| CRDCDH-3026 TC201 Data Explorer | `tests/DataSubmissions/GC/CRDCDH-3026/test_TC201_CRDCDH-3026_VerifyDataExplorerMetadataView.py` | DSFlow |
| CRDCDH-686 TC03 consent code (Excel) | `tests/DataValidation/GC/CRDCDH-686-Partial/TC03_….tsv` | DataValidation_Excel |
| CRDCDH-699 CTDC TC101 (Excel) | `tests/DataValidation/CTDC/CRDCDH-699-CTDC/TC101_….tsv` | DataValidation_Excel |
| CRDCDH-699 ICDC TC36 (Excel) | `tests/DataValidation/ICDC/CRDCDH-699-ICDC/TC36_….tsv` | DataValidation_Excel |

Needs: `SubmitterApiToken` (CLI; **fails** if empty), `automation_CompletedStudy` (TC201), Python 3.13+ for the CLI.

---

## `CRDC_PBAC`

Serial. EnableAll is forced **last** when collected (`tests/conftest.py`). TC16/TC17 skip when `MongoUri` is empty.

```bash
pytest -m CRDC_PBAC
pytest tests/Pbac -m CRDC_PBAC -k DefaultPermissions
pytest tests/Pbac -m CRDC_PBAC -k 'CheckedPermissions and not UncheckedPermissions'
pytest tests/Pbac -m CRDC_PBAC -k UncheckedPermissions
pytest tests/Pbac/test_TC16_CRDC-PbacManageScope-Admin.py tests/Pbac/test_TC17_CRDC-PbacManageScope-Fedlead.py
pytest tests/Pbac/CRDCDH-502 tests/Pbac/CRDCDH-2175
pytest tests/SuiteSetup/test_EnableAllPermissions.py
```

| File | What | Also on |
|---|---|---|
| `test_TC01` … `test_TC05` `*DefaultPermissions*` | defaults Fedlead, Dcp, Admin, Submitter, User | |
| `test_TC06` … `test_TC10` `*CheckedPermissions*` | positives; **TC09 is also Smoke** | Regression (TC07–TC10); TC06 PBAC only |
| `test_TC11` … `test_TC15` `*UncheckedPermissions*` | negatives; TC13 is Master | Regression |
| `test_TC16_CRDC-PbacManageScope-Admin.py` | Admin list totals vs DocumentDB `count`. **Skips** if `MongoUri` empty | Regression |
| `test_TC17_CRDC-PbacManageScope-Fedlead.py` | Fedlead Users vs `role: Federal Lead`. **Skips** if `MongoUri` empty | Regression |
| `CRDCDH-502/test_TC01_CRDCDH-502_AssignDataCommonsPersonnel.py` | Admin Edit User Data Commons field; never Save | Regression |
| `CRDCDH-2175/test_TC01_CRDCDH-2175_RequestAccessStudiesInstitution.py` | Submitter Request Access dialog; never Submit | Regression |
| `tests/SuiteSetup/test_EnableAllPermissions.py` | restore all roles | |

---

## `CRDC_DSFlow` and `CRDC_DataFileUpload`

`tests/DataSubmissions/GC/`. DSFlow collects **14 of 15** Katalon cases. Data File Upload is **15** cases on the marker (Katalon DFU 13 plus TC28 unicode and TC29 zip).

```bash
pytest -m CRDC_DSFlow
pytest -m CRDC_DataFileUpload
```

| File | Markers |
|---|---|
| `CRDCDH-697/test_TC01_CRDC-VerifyDataSubmissionHeaders.py` | Smoke, DSFlow |
| `CRDCDH-675/test_TC11_CRDCDH-675_VerifyDataFileUploadViaCLI.py` | DataFileUpload, Regression |
| `CRDCDH-697/test_TC13_CRDCDH-697_VerifyDataFileSizeAndMd5Mismatch.py` | DataFileUpload, Regression (CLI errors) |
| `CRDCDH-1228/test_TC12_CRDCDH-1228_VerifyMetadataUploadViaCLI.py` | DataFileUpload, Regression |
| `CRDCDH-1225/test_TC15_CRDCDH-1225_DownloadSubmittedDataFromDataView.py` | DSFlow, Regression, Parallel (export controls only) |
| `CRDCDH-1804/test_TC14_CRDCDH-1804_VerifyDataViewDeleteRecordsTooltips.py` | DSFlow, Regression (records vs data files; no deletion) |
| `CRDCDH-699/test_TC18_CRDCDH-699_VerifyDataFilesNodeDeletion.py` | DSFlow, Regression (CLI upload, delete all data files, verify empty or removed) |
| `CRDCDH-1163/test_TC16_…DCPValidationAfterSubmissionSubmittedMetadata.py` | Smoke, DSFlow |
| `CRDCDH-1163/test_TC17_…DCPValidationAfterSubmissionSubmittedDataFiles.py` | DSFlow, Regression |
| `CRDCDH-1051/test_TC25_…VerifyDcpCrossValidation.py` | Smoke, DSFlow, DataValidation |
| `CRDCDH-1051/test_TC26_…VerifyCrossValidationReleaseMessage.py` | DSFlow, Regression |
| `CRDCDH-1394/test_TC24_…VerifyCrossValidationRelease.py` | DSFlow, Regression |
| `CRDCDH-1390/test_TC40_…CrossValidationExportWithIssues.py` | DSFlow, Regression |
| `CRDCDH-3138/test_TC27_…VerifyCrossValidationImprovements.py` | DSFlow, Regression |
| `CRDCDH-514/test_TC06_…VerifyFullDataSubmissionHistory.py` | Smoke, DSFlow |
| `CRDCDH-1035/test_TC101_…VerifyValidationResultsExportAllRoles.py` | Smoke, DataValidation, Regression |
| `CRDCDH-887/test_TC101_…ColumnRequiredBatchErrors.py` | Smoke, DataValidation, Regression |
| `CRDCDH-2864/test_TC102_…BatchErrorsCompositeIdRequiredProperty.py` | Smoke, DataValidation, Regression |
| `CRDCDH-1405/test_TC101_…CLINoFileIdVerifyFinalManifest.py` | Smoke, DataFileUpload, Regression |
| `CRDCDH-1405/test_TC102_…CLIBatchVerificationInUIDataFiles.py` | DataFileUpload, Regression |
| `CRDCDH-1405/test_TC102_…CLIBatchVerificationInUIMetadata.py` | DataFileUpload, Regression |
| `CRDCDH-1405/test_TC107_…UploadActivitiesBatchErrorsGC.py` | DataFileUpload, Regression |
| `CRDCDH-1405/test_TC100_…CLIInvalidFileIdFormatGC.py` | DataFileUpload, Regression (CLI errors; Mongo count 0 skip if URI empty) |
| `CRDCDH-3027/test_TC30_…CLIMissingArchiveManifest.py` | DataFileUpload, Regression (`omit_archive_manifest`) |
| `CRDCDH-3027/test_TC31_…CLIBadArchiveManifestMd5.py` | DataFileUpload, Regression |
| `CRDCDH-3027/test_TC32_…CLIBadArchiveManifestFileSize.py` | DataFileUpload, Regression |
| `CRDCDH-3027/test_TC33_…CLIArchiveManifestWrongColumns.py` | DataFileUpload, Regression |
| `CRDCDH-3027/test_TC34_…CLIArchiveManifestMissingColumn.py` | DataFileUpload, Regression |
| `CRDCDH-3027/test_TC29_…VerifyZipDataFileUploadViaCLI.py` | DataFileUpload, Regression |
| `CRDCDH-2765/test_TC28_…VerifyUnicodeDataFileUploadViaCLI.py` | DataFileUpload, Regression |
| `CRDCDH-3026/test_TC201_…VerifyDataExplorerMetadataView.py` | Smoke, DSFlow |
| `CRDCDH-3026/test_TC202_VerifyDataExplorerStudyListVsMongo.py` | DSFlow, Regression (Admin, serial; skips without Mongo configuration) |

---

## `CRDC_DataValidation` / `CRDC_DataValidation_Excel`

Excel/TSV runner: both Excel markers. Also **887, 2864, 1051, 1035** carry `CRDC_DataValidation` without the `_Excel` marker.

```bash
pytest tests/DataValidation -m CRDC_DataValidation_Excel
pytest -m CRDC_DataValidation
```

| Stem | Path |
|---|---|
| TC03 consent / pattern | `GC/CRDCDH-686-Partial/` (**Smoke**) |
| TC07–TC10, TC20 | `GC/CRDCDH-686-Partial/` |
| TC04, TC05 | `GC/CRDCDH-699/` |
| TC01 external URL | `GC/CRDCDH-2561/` (fails on study until [CRDCDH-4077](https://tracker.nci.nih.gov/browse/CRDCDH-4077); program URL still errors) |
| TC101 long-form CTDC | `CTDC/CRDCDH-699-CTDC/` (**Smoke**, **CTDCSuite**) |
| TC103, TC104 CTDC | `CTDC/CRDCDH-699-CTDC/` (**CTDCSuite**) |
| TC36 related property ICDC | `ICDC/CRDCDH-699-ICDC/` (**Smoke**) |
| TC35, TC37 ICDC | `ICDC/CRDCDH-699-ICDC/` |

Details: [excel-ds-validation.md](excel-ds-validation.md).

---

## `CRDC_SubmissionRequests`

```bash
pytest -m CRDC_SubmissionRequests
pytest -m CRDC_SubmissionRequests -k 3948
```

| File | Also on |
|---|---|
| `CRDCDH-332/test_TC01_CRDC_Submission_Request-AllFields.py` | Smoke |
| `CRDCDH-3948/test_TC01_…_New_SaveRequiresNewContent.py` | |
| `CRDCDH-3948/test_TC02_…_InProgress_SaveRequiresNewContent.py` | |
| `CRDCDH-3948/test_TC03_…_InRevision_SaveRequiresNewContent.py` | |
| `CRDCDH-3948/test_TC04_…_Reopened_SaveRequiresNewContent.py` | |
| `CRDCDH-3952/test_TC01_…_SectionD_DateTooltips.py` | |

---

## `CRDC_CTDCSuite`

Partial port of Katalon `CRDC_CTDCSuite.ts` (12 cases). Excel 699 **TC101** (also Smoke) and **TC103**; PW-only **TC104** (CDE PV) is marked too. Not ported: 1405 batch/CLI, 697 CLI, 1382 Data View, 1051 TC38, 3839 TC03.

```bash
pytest -m CRDC_CTDCSuite
bash ci/run_suite.sh CRDC_CTDCSuite
```

| Stem | Also on |
|---|---|
| TC101 long-form VR | Smoke, DataValidation_Excel |
| TC103 consent-code VR | DataValidation_Excel |
| TC104 CDE PV (`NO1`) | DataValidation_Excel (PW extra; not in Katalon `.ts`) |

Serial (shared `autoQA` study). DCP pins ingest to 4.10.0 (TC103/TC104 DCP-first; TC101 Submitter → DCP pin → Submitter).

---

## `CRDC_Regression`

Overlap only (no Regression-only files). Includes PBAC positives/negatives (not TC06), 887, 2864, 1035 TC101, 675 TC11, 697 TC13, 1228 TC12, 1405 TC101, both 1405 TC102, 1405 TC107, 1394 TC24, 1051 TC26, 1390 TC40, 3138 TC27, 1163 TC17, 1225 TC15, 1804 TC14, 699 TC18, 3948 TC03, and Aux TC12.

```bash
pytest -m CRDC_Regression
```

---

## `CRDC_Parallel`

PW-only extra (not a Katalon `.ts`). Isolation-safe Hub cases for pytest-xdist. Keep Katalon markers 1:1; this marker is added alongside them. Warm `auth/<profile>/*.json` first so four workers are not all OTPing.

```bash
pytest -m CRDC_Parallel -n 4 --dist loadfile
```

`--dist loadfile` keeps TC18’s six roles on one worker. Launcher suite **Parallel (xdist)** is the same command for All; one node from the dropdown stays serial (`-n 0`). Do not use `bash ci/run_suite.sh CRDC_Parallel` (that script forces `-n 0` plus EnableAll).

**On the marker:** all 15 Data File Upload cases; New-only / read-only DS (697 TC01, 887 TC101, 1035 TC101, 1225 TC15, 2864 TC102, 3026 TC201); Aux TC02, TC05, TC08–TC12, TC13+TC14, TC15+TC16, TC18, 4006, 4027 SDM; SR 332 TC01, 3948 TC01–TC04, 3952 TC01.

**Not on the marker:** PBAC and EnableAll; Submit/Release/Complete (1163 TC16/TC17, 1394 TC24, 1051 TC25/TC26, 1390 TC40, 3138 TC27, 514 TC06); Excel VR; Aux TC03/TC04 and 3913 CSV totals. Those are the Serial remainder (no extra marker): leave them off `CRDC_Parallel`.

---

## Serial remainder

DSFlow 1804 TC14 uses fixed participant IDs. DSFlow 699 TC18 stays serial until deletion with the shared CLI manifest is verified safe under concurrent uploads. This is separate from Auxiliary TC18 (six-role login).

PW-only execution split, not a Katalon `.ts` and not a `CRDC_Serial` pytestmark. Live Hub cases that are not on `CRDC_Parallel`. Default for a new isolation-unsafe case: do nothing extra. Includes PBAC, so All uses the EnableAll wrap (`ci/run_suite.sh` is fine; it already forces `-n 0`).

```bash
pytest -m 'not unit and not CRDC_Parallel'
bash ci/run_suite.sh 'not unit and not CRDC_Parallel'
```

Launcher suite **Serial (remainder)** is the same expression for All. One node from the dropdown stays serial (`-n 0`) without the wrap.

Run everything Hub once: Parallel `-n 4`, then this remainder. Do not also run Smoke/DFU in the same night if you want each case once.

---

## Unit

No browser, no Hub. Uses committed `config/*.yaml.example` when `qa.yaml` is missing.

```bash
pytest tests/unit -m unit
```

`tests/unit/test_*.py` — locators, config, Mongo skip + fake client, CLI helper, PBAC sheet, Excel loader, TOTP, etc.
