# crdc-dh-automation-pw

Playwright Python test framework for **CRDC Data Hub**. It is a behavior-preserving port of [`crdc-dh-automation`](../crdc-dh-automation) (Katalon / Selenium / Groovy), moved suite by suite. A Katalon suite is retired only after its Playwright version matches it on the same profile.

**New to the team?** Start at **[docs/onboarding.md](docs/onboarding.md)** (setup, how a test is wired, how to run, saved sessions, CI). **Which tests sit in which suite:** [docs/suite-catalog.md](docs/suite-catalog.md). After a Hub DB wipe, reseed studies / programs / users with [docs/environment-seed-checklist.md](docs/environment-seed-checklist.md). Port plans and Katalon gap list: [docs/dev/](docs/dev/). Background and phases: [`ai/crdc/Playwright-Migration-Plan.md`](../../ai/crdc/Playwright-Migration-Plan.md).

## What is ported

| Area | Marker(s) | Where | State |
|---|---|---|---|
| Smoke | `CRDC_Smoke` | spread across the folders below | All 20 cases linked in Katalon `CRDC_Smoke.ts` are ported and audited against Katalon |
| Auxiliary | `CRDC_Auxiliary` | `tests/AuxiliaryTests/` | 13 of 13 runnable Katalon cases (TC15/TC16 and TC13/TC14 are combined create-then-edit), plus PW-only Release Notes (CRDCDH-4006), six-role login (TC18) and SDM (CRDCDH-4027). TC11 creates a Data Submission then queries DocumentDB (`submissions`); it skips when `MongoUri` is empty |
| PBAC | `CRDC_PBAC` | `tests/Pbac/`, `tests/SuiteSetup/` | TC01-TC05 defaults, TC06-TC10 positives, TC11-TC15 negatives, TC16–TC17 manage-scope vs DocumentDB (skip if `MongoUri` empty), CRDCDH-502 Assign DCP, CRDCDH-2175 Request Access, then EnableAll |
| Data Submissions (DSFlow) | `CRDC_DSFlow` | `tests/DataSubmissions/GC/` | 13 of 15 Katalon cases collected, including Data View export controls, Delete tooltips and data file deletion. [Port status](docs/dev/katalon-suite-port-status.md): TC202 and TC23 remain. |
| Data File Upload | `CRDC_DataFileUpload` | `tests/DataSubmissions/GC/` | 15 on the marker (Katalon DFU plus zip/unicode CLI). Dual-run vs Katalon still required before retiring the Katalon suite |
| Data validation | `CRDC_DataValidation_Excel` | `tests/DataValidation/` | 15 cases for GC, ICDC and CTDC, defined as TSV (Excel also works); see [docs/excel-ds-validation.md](docs/excel-ds-validation.md) |
| CTDC | `CRDC_CTDCSuite` | `tests/DataValidation/CTDC/` | Partial: 699 TC101, TC103, and PW-only TC104. Remaining Katalon CTDC cases not ported |
| Submission Requests | `CRDC_SubmissionRequests` | `tests/SubmissionRequest/` | CRDCDH-332 TC01, CRDCDH-3948 TC01-TC04, CRDCDH-3952 TC01 |

**Not ported yet:** notification emails, GraphQL/API cases, the remaining DSFlow cases, and the remaining Submission Request cases. Run `pytest --collect-only -q -m <marker>` to see exactly what a marker selects.

## Requirements

- Python 3.11+
- Chromium (installed via Playwright)

## Setup

```bash
cd crdc-dh-automation-pw
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[ui]"
playwright install chromium
cp config/qa.yaml.example config/qa.yaml
```

Fill `config/qa.yaml` from the matching Katalon profile (`AdminEmail`, `AdminPassword`, `AdminSecret`, plus Fedlead / Dcp / Submitter / User / Master). Same idea as `Profiles/CRDC_QA.glbl`: one file holds the Hub URL and the Login.gov accounts.

Use `dev` or `qa2` the same way (`cp config/qa2.yaml.example config/qa2.yaml`). Pick which file with `CRDC_PROFILE` (default `qa`). `config/dev.yaml`, `qa.yaml`, and `qa2.yaml` are gitignored. Do not commit them.

CLI-only install (no runner UI): `pip install -e .`. Lint extras: `pip install -e ".[dev]"`.

## Run tests

The usual way is the **local UI**. Use pytest on the command line when you want one marker or one file. Case lists: [docs/suite-catalog.md](docs/suite-catalog.md).

### Local UI

```bash
python launcher.py
```

Or double-click `launcher.command` (macOS) / `launcher.bat` (Windows). Pick Dev/QA/QA2 and a suite, watch the log. The **Test** dropdown defaults to All (the whole suite); pick a case to run one node. Smoke, PBAC, Data Submissions (DSFlow), and Serial remainder run EnableAll first (Smoke, DSFlow, and Serial also restore after) when Test is All. Live suites need `config/<profile>.yaml`; Unit does not. Tick **Headed** to watch Chromium. Closing the window stops an in-progress run.

### Command line

Activate the venv. Default profile is `qa` (`CRDC_PROFILE=dev` or `qa2` to change). Any selection that includes PBAC (Smoke, Regression, PBAC) is **serial** — do not pass `-n`. Isolation-safe Hub cases: `pytest -m CRDC_Parallel -n 4 --dist loadfile` (do not use `ci/run_suite.sh` for that marker). Remainder: `pytest -m 'not unit and not CRDC_Parallel'` (serial; EnableAll wrap).

```bash
pytest tests/unit -m unit
pytest -m CRDC_Auxiliary
pytest -m CRDC_Auxiliary --headed
pytest -m CRDC_Smoke
pytest -m CRDC_PBAC
pytest -m CRDC_DSFlow
pytest -m CRDC_DataFileUpload
pytest -m CRDC_Parallel -n 4 --dist loadfile
pytest -m 'not unit and not CRDC_Parallel'
pytest -m CRDC_SubmissionRequests -k 3948
pytest tests/DataValidation -m CRDC_DataValidation_Excel
pytest tests/DataValidation -m CRDC_DataValidation_Excel -k TC08
```

- Upload CLI (CRDCDH-1405 TC101): `SubmitterApiToken` in the yaml and Python 3.13+ (fails, not skips, without the token).
- Auxiliary TC11 and PBAC TC16/TC17: skip when `MongoUri` / `MongoDatabase` are empty.
- Data File Upload TC100 / TC102: fail when `MongoUri` / `MongoDatabase` are empty (Katalon parity).
- Data Explorer TC201: needs the `automation_CompletedStudy` study seeded on the environment. Full Hub reseed (studies, programs, users) after a DB wipe: [docs/environment-seed-checklist.md](docs/environment-seed-checklist.md).

Each run writes `reports/report-YYYYMMDD-HHMMSS.html`. Failed live tests attach a screenshot and a Hub-tab trace under `test-results/`. More commands, traces, and `--headed`: [docs/onboarding.md](docs/onboarding.md#run-tests).

Optional lint (does not run on `git commit`): `ruff check src tests` and `mypy src/crdc_pw`.

## Layout

```
config/          # *.yaml.example committed; dev.yaml / qa.yaml / qa2.yaml gitignored
locators/CRDC/   # YAML object repository (Katalon paths preserved)
src/crdc_pw/     # loader, config, auth, hub, pages, utils
tests/unit/      # no browser
tests/AuxiliaryTests/  # numbered TCs at this level; CRDCDH-3913/, CRDCDH-4006/, CRDCDH-4027/ ticket folders
tests/Pbac/      # TC01–TC17 at this level; CRDCDH-502/ and CRDCDH-2175/ ticket folders (Katalon layout)
tests/SuiteSetup/  # EnableAllPermissions (CRDC_PBAC restore, Master)
tests/DataSubmissions/   # DS flow cases by ticket folder (GC/CRDCDH-####/)
tests/DataValidation/    # TSV-defined metadata validation cases (GC|ICDC|CTDC/<ticket>/TC*.tsv)
tests/SubmissionRequest/ # SR form and list cases by ticket folder
InputFiles/CRDC/ # PBACPermissions.xlsx, MetadataData/<case>/ upload + expected TSVs
docs/            # onboarding, suite catalog, env seed, Excel DS; port plans in docs/dev/
ui/              # local Flask test-runner (python launcher.py)
launcher.py      # opens the UI in a browser (also launcher.command / launcher.bat)
tools/           # crdc-datahub-cli-uploader (used by the CLI case)
auth/            # storage_state JSON (gitignored)
ci/              # GitHub Actions helper that writes the gitignored yaml from secrets
```

Look up a locator with the Katalon path:

```python
hub.locators.get("CRDC/AILocators/Global/Header/Desktop/UserName-Btn")
```

Saved Login.gov sessions (`auth/`) and GitHub Actions: [docs/onboarding.md](docs/onboarding.md). CI secrets and `run_suite.sh`: [ci/README.md](ci/README.md).
