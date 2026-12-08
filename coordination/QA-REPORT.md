# HW-SPRINT-001 verification report

Verification date: 2026-12-08. Local setup: macOS arm64, Python 3.11, pinned packages, Google Chrome via Playwright.

## Automated checks

| Command or check | Observed result |
| --- | --- |
| `unzip -t work/HeatWise_GitHub_Starter.zip` | Passed. The archive contained the Streamlit starter and no Git metadata. |
| `python -m pip install -r requirements.txt` in a clean Python 3.11 venv | Installed all pinned dependencies successfully. |
| `python -m pip check` | No broken requirements. |
| `python -m pytest -q` | 16 passed on the clean environment. Includes existing tests, snapshot schema, missing data, duplicate/malformed records, geography joins, search, comparison selection, filtering, and app startup. |
| `python -m streamlit run app.py --server.headless true --server.address 127.0.0.1 --server.port 8766` | Started in the clean environment and served the final app to Chrome. The starter also returned `ok` from its localhost health endpoint. |
| `python tests/browser_smoke.py ../heatwise-final-screens --extended` | Passed. Desktop dataset, Astoria search and CSV, keyboard activation of comparison, two scored locations, empty state and reset, official map with 197 polygons and table, 390 px mobile layout and NTA search, Methods navigation, invalid and partially valid CSV uploads, upload coordinates, CSV spreadsheet formula handling, and labeled demo. |
| `shasum -a 256 data/nyc*` | Both raw public artifacts matched the provenance checksums. Direct official downloads and join coverage were independently checked against the supplied datasets. |
| `git diff --check` | Passed. |

Linux dependency resolution passed a pip dry run with `--ignore-installed --only-binary=:all: --implementation cp --python-version 3.11` and x86-64 manylinux platform tags for glibc 2.31, 2.28, 2.27 and 2.17. This verified wheel availability and resolution. Actual execution on Linux and the hosted Community Cloud build remain unverified.

## Manual checks and fixes

- Visually inspected the running desktop overview and map and the 390 px emulated mobile overview. Checked legibility of score labels and the map legend, availability of tables with numeric scores, input labels, and visible boundaries. Chrome also verified that the narrow page had no horizontal page overflow and that the Compare tab could be activated by keyboard.
- Replaced the runtime dependency on the failing Socrata endpoint with verified public snapshots. Collapsed the two equivalent BX0802 records and verified a 197-of-197 boundary join. Fixed score coercion that previously truncated fractional scores, added visible empty and missing-source states, removed fabricated environmental fields from the demo, and replaced deprecated Streamlit width arguments.
- Validated filtered downloads with real browser downloads and CSV parsing. Uploaded neighborhood labels with spreadsheet formula prefixes are escaped for export.
- Confirmed no uncaught page errors in the tested Chrome flows. Other browser engines, physical mobile devices, screen readers, and a formal accessibility conformance audit remain unverified.

## Release boundaries

Git history is local. GitHub authentication is unresolved, no remote is configured, and no hosted or public release has been attempted. The README documents Community Cloud configuration and hosted acceptance checks. NYC scores remain a dated historical snapshot. The uploaded-point basemap can depend on external tiles.

## HW-SPRINT-002 source verification

Compared the bundled NYC Health CSV with [Health Department indicator 2411](https://github.com/nychealth/EHDP-data/blob/production/indicators/data/2411.json). Mapped indicator GeoID values to published NTACode values via the CSV’s GEOCODE field. All 197 unique NTA scores matched. The CSV contains an extra GEOCODE for the same Kingsbridge-Marble Hill score. Verified all 197 NTA codes against the bundled City Planning boundaries. The [EquityNYC indicator](https://equity.nyc.gov/domains/core-infrastructure-and-environment/heat-vulnerability-index) identifies 2023 and NTA2020, and the [Open Data catalog](https://catalog.data.gov/dataset/heat-vulnerability-index-rankings) lists June 17, 2024 as its issue date and August 27, 2020 as the satellite surface temperature observation date.

Local prepublication audit verified the unchanged v0.1 tag and scanned 44 then-reachable blobs for private-key headers, common provider tokens, credential-bearing URLs, likely secret assignments, user-directory paths and email strings. Filename and size review covered all tracked paths and reachability from existing history. No content matches were found. Existing Git author/committer metadata contains a work email and needs approval before unchanged history is made public. No remote was configured.

The planned Astoria pilot tasks were dry-run using the bundled snapshot. Four results were confirmed, with HVI 2 for Astoria (Central) and 3 for Old Astoria-Hallets Point. All four joined to boundaries and exported to CSV. This was an engineering dry run. The volunteer sessions and questionnaire collection are pending.

### Local browser and accessibility checks

- `python -m pytest -q`: 19 passed. New regressions cover historical date labels, boolean score rejection and vegetation values in uploaded CSVs.
- `python tests/browser_smoke.py ../heatwise-sprint-002-screens --extended`: passed on Chrome at 1440 and 390 px, including effective caption contrast, keyboard tab activation, mapped scores and attribution, official CSV provenance, and uploaded comparisons. Reviewed the desktop map and mobile overview screenshots.
- Ran axe-core 4.10.3 using WCAG 2.0/2.1 A and AA rule tags on Overview, Map and Methods at both widths. The first scan reported caption contrast failures caused by Streamlit’s default opacity. The rerun reported zero automatic violations across the six views. Widget ARIA and chart/tab contrast checks still need manual review. Screen-reader and physical-device testing remain pending.

## HW-SPRINT-003 release verification

Local verification on 2026-12-08, macOS with Python 3.11 and Google Chrome via Playwright.

| Check | Result |
| --- | --- |
| `python -m canopy` | Unauthenticated attribute download succeeded and produced 262 validated records. Snapshot SHA-256: `a36590e95e440041e7a4de081fc40410afda3f0ddbaa3b662b1e99f5d09c78aa`. The file and download staging directory are ignored by Git. |
| Exact geography and coverage check | All 262 canopy NTA IDs equal the set of 262 official boundary IDs. All 197 HVI records have valid canopy, and 65 canopy-only areas are excluded from the paired charts. Verified Astoria (Central) at 13.69% and Kingsbridge-Marble Hill at 20.14%. |
| `python -m pip check` and `python -m pytest -q` | No broken requirements. 45 tests passed, including source schema, identifier joins, malformed/duplicate values, area/percentage checks, missing coverage, genuine zero values, empty filters, failed requests and stable benchmark. |
| `python tests/browser_smoke.py ../heatwise-v02-regression --extended` | Existing dashboard, keyboard tab activation, filters, comparison, official map, CSV, upload validation, upload map and demo passed on localhost. |
| `python tests/browser_insights.py ../heatwise-v02-screens` | Checked actual profile values, 19.67% benchmark, dated satellite measurement, 197 points and 48 highlighted, tooltip, table, combined Queens/HVI filters, filter recovery and community links. Desktop used a local snapshot with external browser requests intercepted. At 390 px, checked navigation, a populated profile, the scatterplot, and no page-width overflow. |
| Visual inspection | Inspected desktop profile and scatterplot and the 390 px mobile explorer screenshots. |
| `git diff --check` | Passed. |

One source-year limitation is that the 2021 canopy measure and published 2023 HVI use different observation periods. The median is unweighted over matched, scored NTAs. NYC Parks’ item references NYC.gov terms and provides no separate permissive license. The canopy snapshot is kept local for this release. GitHub and hosted deployment remain deferred. Physical devices, other browser engines, and screen-reader behavior remain unverified for the new views.

## HW-SPRINT-004 local release verification

- Identified v0.2 at `e8aa2064e2139d726ac53ccb933933958d803913`. The baseline ran 45 pytest cases and passed the existing Chrome smoke tests. The original local process was left running while testing the release candidate on separate localhost ports.
- Installed `requirements.txt` into a fresh Python 3.11 environment. `python -m pip check` reported no broken dependencies. Streamlit startup returned `ok` at its local health endpoint. `python -m pytest -q` passed all 59 cases in the clean environment.
- Verified 262 exact directory-to-boundary keys, 197 HVI scores, and 262 available canopy percentages in the local snapshot. Parsed all 262 generated reports and confirmed each had one 612 × 792 point page and the matching NTA identifier. Unit tests exercised missing measurements, zero canopy, an absent benchmark, and an invalid directory schema.
- `python tests/browser_research.py ../v03-qa` against the QA app downloaded and parsed two actual PDFs, one for Astoria (Central) and one for St. Michael's Cemetery with canopy and no HVI. It verified the borough chart and table, two comparison narratives, neighborhood context including missing data, and Research methods on a 390 px viewport.
- `python tests/browser_smoke.py ../v03-qa/legacy --extended` and `python tests/browser_insights.py ../v03-qa/insights` passed. They covered existing official, upload, demo, filtering, compare, map, CSV, profile, scatterplot and empty-state flows.
- Reviewed the downloaded representative PDF rendered by macOS sips on white, and inspected desktop and 390 px mobile screenshots. The bundled Poppler renderer failed to initialize its font configuration on this host; macOS rendering provided the visual check.
- Axe-core 4.10.3 checked eight combinations of Reports, Community Action, Research methods, and Canopy explorer at 1440 and 390 px. It reported no automated violations. Some framework ARIA and chart contrast checks were inconclusive for Canopy explorer. Physical mobile devices, screen readers, and live hosting remain unverified.
- The canopy snapshot remains outside Git. No repository was published or deployed. The commit-email and canopy-terms questions remain open.

## HW-SPRINT-005 local release verification

- Baseline v0.3 at `deec206e822cda452926906cfb98cdbc155e52c5` passed 59 tests. The release candidate passed 68 tests in the independently installed Python 3.11 environment. `python -m pip check` reported no broken dependencies and localhost Streamlit health returned `ok`.
- Reverified all 262 unique NTA directory/boundary matches and canopy percentages in range. 197 areas had HVI, and 65 had canopy only. The mobile map test confirmed the original 197 scored polygons, an outline from the selected area's actual geometry, its HVI and canopy, and keyboard access from the profile to the planner.
- Existing `tests/browser_smoke.py --extended`, `tests/browser_insights.py` and `tests/browser_research.py` passed on the v0.4 candidate. Those cover map, official and uploaded CSV, demo, comparisons, profiles, canopy and neighborhood reports. Final planner-only fixes leave those paths unchanged.
- `tests/browser_planner.py` verified template editing, draft retention across views, a two-page PDF with exact edited text, keyboard navigation and confirmed reset at 390 px, and removal of the prepared export after a subsequent edit. An intermittent Streamlit download cancellation during rapidly changing views was reproduced. The explicit prepare step was added so a PDF is created from the saved draft after editing.
- Automated PDF checks covered missing observations and optional fields, draft notice, literal user text, correct geographic codes and dated values, oversized input, and longer text paginating without dropping ends of fields. The sample two-page PDF was downloaded in Chrome and both pages were rendered using macOS sips and visually checked.
- The original pilot remains unchanged. The v0.4 extension was dry-run via browser verification. No volunteer responses or project outcomes were collected.
- No GitHub push, hosted deployment, municipal request or outreach was made. The canopy snapshot remains ignored by Git. Reuse terms and prior commit author-email exposure remain open.
- Repeated the final prepared export flow twice successfully. Clearing a project category is handled without losing text or generating an invalid proposal. Axe-core 4.10.3 ran on the populated planner and map at 1440 and 390 px with zero automated violations. Some Streamlit/Plotly map ARIA and contrast checks remain inconclusive. Physical-device and screen-reader checks remain pending.

## v0.5 local release verification

On December 8, 2026, the v0.4 baseline passed 68 pytest tests and four Chrome suites. The final candidate ran on Python 3.11.14 using an independently installed pinned environment on macOS. Loopback health returned `ok`, and `python -m pip check` reported no broken requirements. The validated local source files contained 197 scored HVI areas, 262 distinct canopy rows and 262 NTA boundary features. All 197 HVI areas matched canopy by exact NTA code. Canopy-source timeout and local-snapshot behavior were exercised by automated tests. The final Chrome runs used the validated local canopy snapshot.

| Check | Command or procedure | Result |
| --- | --- | --- |
| Automated regression | `python -m pytest -q` | 94 passed. Includes record validation and CRUD, malformed/oversized imports, JSON round-trip, filtered CSV, count coverage, planner state, data-source errors, and PDFs. |
| Overview and uploads | `python tests/browser_smoke.py ../v05-qa/regression/smoke --extended` | Passed search, compare, map, 197 mapped keys, CSV, empty states, mobile navigation, invalid and partial CSV uploads, and the labeled fictional environmental demo. |
| Environmental views | `python tests/browser_insights.py ../v05-qa/regression/insights` | Passed sourced profiles, canopy scatter and filters, benchmark explanation, resource links, and 390 px navigation. |
| Research reports | `python tests/browser_research.py ../v05-qa/regression/research` | Passed two one-page PDF downloads and parsing, borough views, and area without HVI. |
| Project planning | `python tests/browser_planner.py ../v05-qa/regression/planner` | Passed 390 px map selection, keyboard profile-to-planner activation, confirmed reset, desktop draft edits, and a two-page proposal download. |
| Activities | `python tests/browser_activities.py ../v05-qa` | Passed planner prefill, confirmation, create/edit/delete, valid and malformed JSON restore, CSV values, filters, an isolated 390 px session, and keyboard save. Screenshots contain synthetic internal QA records only. |
| Accessibility | axe-core 4.10.3, six scans covering the tracker and empty/populated dashboard at 1440 and 390 px | No automated WCAG 2.0/2.1 A or AA rule violations flagged in those scans. Representative screenshots reviewed. |

Browser commands used `HEATWISE_URL=http://127.0.0.1:8784` and installed Chrome. Real volunteer testing, physical mobile devices, screen readers, full keyboard focus order, and manual map contrast checks are pending. GitHub and hosted release verification remain deferred. [Launch readiness and blockers](LAUNCH-READINESS.md)
