# Katalon suite port status

Planning map of **`crdc-dh-automation` Test Suites** vs this repo. Use it to pick the next slice. File-level “what is collected today”: [suite-catalog.md](../suite-catalog.md).

**Cutover rule:** dual-run a suite on the same profile until it matches Katalon, then retire that Katalon `.ts`. Not a big-bang switch.

Counts below **exclude** Katalon `EnableAllPermissions` (suite setup; Playwright CI / `run_suite.sh` / the local UI wrap Smoke, PBAC, and DSFlow). A case can sit on more than one suite.

Update this file when a suite is complete or a wave lands.

---

## Scoreboard

| Katalon suite | Cases | Playwright | Status | Next |
|---|---:|---|---|---|
| `CRDC_Smoke` | 20 | 20 | **Done** (audited) | Keep dual-run |
| `CRDC_Auxiliary` | 14 | 14 as 13 files (create+edit combined) | **Done** | Keep dual-run |
| `CRDC_PBAC` | 19 + EnableAll | 19 + EnableAll | **Done** | Keep dual-run; serial only |
| `CRDC_DataFileUpload` | 15 | 15 | **Done** (files on marker; keep dual-run) | DSFlow remainder |
| `CRDC_DSFlow` | 15 | 14 | **Partial** | Waves 3–4 Katalon comparison; [Wave 5](dsflow-port.md) TC23 |
| `CRDC_DataValidation` | 27 | ~11 of the Katalon links (Excel + a few pytest files) | **Partial** | TSV gaps, then UI batch / Data View / dbGaP |
| `CRDC_SubmissionRequests` | 19 | 5 (+ PW-only 3952) | **Partial** | After DSFlow, or in parallel if SR-focused |
| `CRDC_Regression` | 96 | Overlap only (not a full suite port) | **Partial** | Follows the other suites; add the marker as cases land |
| `CRDC_ICDCSuite` | 9 | 3 Excel (699 TC35–TC37) | **Partial** | After GC DS / DV |
| `CRDC_CTDCSuite` | 12 | 2 Excel (699 TC101, TC103) + PW extra TC104 on `CRDC_CTDCSuite` | **Partial** | Remaining 10 Katalon cases after GC DS / DV |
| `CRDC_EmailNotifications` | 26 | 0 | Not started | Defer (Gmail oracle) |
| `CRDC_API` | 3 | 0 | Not started | Defer (GraphQL, no browser) |
| `CRDC_DebugSuite` | scratch | — | Skip | Not a product suite |
| `CRDC_Quickrun` | 1 (332 TC02) | 0 | Skip as a suite | TC02 is on SR remainder |

**Suggested order:** (1) DSFlow remainder ([dsflow-port.md](dsflow-port.md)), (2) Submission Request remainder, (3) Data Validation remainder, (4) ICDC / CTDC suites, (5) Email, (6) API.

---

## Done

### Smoke — 20 / 20

All links in `CRDC_Smoke.ts`. Serial because of PBAC TC09. Marker `CRDC_Smoke`.

### Auxiliary — 14 / 14

Katalon scripts TC02–TC05, TC08–TC16, 3913. Playwright combines TC13+TC14 and TC15+TC16.

**PW-only on the same marker:** TC18 six-role login, CRDCDH-4006 Release Notes, CRDCDH-4027 SDM (three files).

TC11 skips when `MongoUri` is empty.

### PBAC — 19 / 19 + EnableAll

TC01–TC17, CRDCDH-502, CRDCDH-2175, EnableAll last. Serial. TC16/TC17 skip when Mongo is empty. 502 / 2175 never Save / Submit.

### Data File Upload — 15 / 15

All links in `CRDC_DataFileUpload.ts` (including zip/unicode CLI: 3027 TC29, 2765 TC28, 3027 TC32). Marker `CRDC_DataFileUpload` + Regression. Mongo asserts on TC100 / TC102 skip when URI is empty. Dual-run vs Katalon on QA still required before retiring the Katalon suite. Files: [suite-catalog.md](../suite-catalog.md).

---

## In progress / partial

### DSFlow — 14 / 15 collected

Wave plan: [dsflow-port.md](dsflow-port.md). Wave 0 (1035 markers), Wave 1a (TC24, TC26), Wave 1b (TC40), Wave 1c (TC27), and Wave 2 (TC17) are in.

**Wave 3 — Playwright QA passed; Katalon dual-run pending:** 1225 TC15 (Data View and Validation Results export controls), 1804 TC14 (Delete tooltips), 699 TC18 (data file node deletion). All three collect on DSFlow and Regression. Only TC15 is on Parallel.

**Wave 4 — Playwright QA passed; Katalon dual-run pending:** 3026 TC202 compares the complete Data Explorer study list with MongoDB. All 39 study pairs matched on Dec 30, 2026. Serial, DSFlow and Regression only.

**Done:** 697 TC01 headers, 1163 TC16 DCP after submitted metadata, **1163 TC17** DCP after submitted data files, 1051 TC25 cross-val, 514 TC06 history, 3026 TC201 Data Explorer metadata, **1394 TC24** Release after Cross Validate, **1051 TC26** ongoing-study Release dialog, **1390 TC40** CV CSV export with issues, **3138 TC27** empty CV + disabled export.

1035 TC101 is Smoke + DataValidation + Regression (not DSFlow), matching Katalon.

**Not ported:**

| Case | Intent |
|---|---|
| 1042 TC23 | Delete submission |

### Data Validation — mixed

Katalon `CRDC_DataValidation.ts` mixes metadata VR (Excel-shaped) with UI batch / Data View / dbGaP scripts.

**Excel runner** (`CRDC_DataValidation_Excel`, [excel-ds-validation.md](../excel-ds-validation.md)): 15 TSV cases. Of the Katalon DV VR links, **686 TC03/07–10/20** and **699 TC04/TC05** are in. Missing from that suite’s VR set: **699 TC19** (data file not found), **699 TC21** (invalid boolean).

**PW extras (not on Katalon DV):** 2561 TC01 external URL; ICDC 699 TC35–TC37; CTDC 699 TC101/TC103 (those three ICDC/CTDC cases also live on ICDC/CTDC suites); CTDC **TC104** (PW-only CDE PV).

**Katalon DV UI scripts still to port** (some overlap Smoke/DSFlow):

- 1007 TC22 — submit blocked when data-file error exists
- 1195 TC101 — empty row/column batch errors
- 887 TC102 — extra / conflict / duplicate batch errors (TC101 is done)
- 1035 TC102 — VR export disabled (TC101 is done)
- 2864 TC101 / TC103 / TC104 — composite id (TC102 is done)
- 1032 TC01 / TC02 — Data View
- 3140 TC01–TC03 — dbGaP id match / suffix / mismatch
- 2554 TC01 — parent nodes as lists
- 3839 TC01 — SR auto-populate program/study (GC)

Pytest files **887 TC101**, **2864 TC102**, **1051 TC25** also carry `CRDC_DataValidation`.

### Submission Requests — 5 / 19

**Done:** 332 TC01 All Fields (also Smoke), 3948 TC01–TC04 (import snackbar / save requires new content).

**PW-only:** 3952 TC01 Section D date tooltips (not on Katalon `CRDC_SubmissionRequests.ts`).

**Not ported:**

| Case | Intent |
|---|---|
| 332 TC02 | Required fields only |
| 304 TC01 | PI auto-populated from profile |
| 564 TC01 | Reviewer reject |
| 1353 TC01 | Unique study name to approve |
| 2171 TC01 | Fedlead can submit |
| 2176 TC01 | Program auto-saved on approval |
| 2219 TC01 / TC02 | Submitter / Fedlead cancel |
| 3798 TC01–TC03 | Reopen, versions, owner transfer |
| 2226 TC01–TC03 | History / comments |

### Regression — not a separate port

Katalon `CRDC_Regression.ts` is a **union** (SR, API, Auxiliary, most DS, PBAC, EnableAll). Playwright `CRDC_Regression` today is only the cases that already have that marker (PBAC positives/negatives except TC06, 887 TC101, 2864 TC102, 697 TC13). Treat cutover as “every Katalon Regression link is ported and marked,” not as its own wave.

### ICDC suite — 3 / 9

**Done (Excel):** 699 TC35, TC36, TC37.

**Not ported:** 1405 TC104 / TC106 CLI + Upload Activities; 887 TC103 / TC104 batch errors; 1051 TC39 cross-val; 3839 TC02 SR auto-populate.

### CTDC suite — 2 / 12

**Done (Excel, marker `CRDC_CTDCSuite`):** 699 TC101, TC103. **PW-only extra on the marker:** 699 TC104.

**Not ported:** 1405 TC103 / TC105 / TC108–TC111; 697 TC101 size/md5; 1382 TC102 Data View delete; 1051 TC38 cross-val; 3839 TC03 SR auto-populate. Add `CRDC_CTDCSuite` when those land.

---

## Not started (defer)

| Suite | Notes |
|---|---|
| Email (26) | DS + SR + miscellaneous Gmail. UI in Playwright later; existing Gmail Python can stay. |
| API (3) | 1526 create+upload; 1551 download CLI/config; 1551 get nodes. HTTP / GraphQL, not the Hub tab. |

`CRDC_DebugSuite` is the same 3948 TC03 repeated. `CRDC_Quickrun` is 332 TC02. Neither needs a Playwright suite marker.

**PW extras (not Katalon cutover suites):** `CRDC_Parallel` marks isolation-safe Hub cases for local `pytest -n 4`. The Serial remainder is `not unit and not CRDC_Parallel` (no per-file marker). Membership is in [suite-catalog.md](../suite-catalog.md). Do not add scoreboard rows. Do not run Parallel through `ci/run_suite.sh`; Serial remainder may use it (EnableAll sandwich, `-n 0`).

---

## How to refresh this file

1. Parse Katalon `Test Suites/CRDC_*.ts` `<testCaseId>` lists.
2. Compare to `pytest --collect-only -q -m <marker>` and [suite-catalog.md](../suite-catalog.md).
3. Move a case from “not ported” to “done” only when it is on the **same marker** as Katalon.
