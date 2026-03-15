# QA summary

- HW-001 — `b8dd622252e5175c07f8360f82d7a15e7a7a67d6`. ZIP integrity passed (`unzip -t`). `python -m pytest -q`: 4 passed. `python -m pip check`: no broken requirements. Headless Streamlit on 127.0.0.1:8765 returned HTTP health `ok`. AppTest checked the simulated official-source error and six-row demo. Sandbox network approval was needed for package downloads and the localhost socket.

- HW-002 — `1f0b59780fa3cfa22c9937d0dea4f14f4ab4c9d1`. python -m pytest -q: 14 passed. Direct city downloads and snapshot-to-boundary join verified. The source has 198 rows and 197 distinct scored NTAs. All 197 join to City Planning polygons. A test exposed the duplicate source GEOCODE for Kingsbridge-Marble Hill. Matching values now collapse; conflicting duplicate data is rejected. AppTest checked official load and missing-snapshot recovery.

- HW-003 — `56524970ad2a47ef93c0cce0e261819d612e7e24`. python -m pytest -q: 14 passed. Local Chrome desktop and 390 px mobile checks passed. Chrome verified literal search, the four-row Astoria CSV with provenance, two-neighborhood comparison, empty state, MapLibre canvas with 197 locations, mapped scores table, mobile NTA lookup and Methods navigation. Desktop overview and map screenshots were visually inspected.

- HW-004 — `dfa6bc2c7bce794a9bf2e6535a4944cd22e38720`. Clean Python 3.11 install, pip check, 16 pytest passes, Linux wheel resolution dry run, and desktop and 390 px mobile Chrome suite passed. Final overview, map and mobile screenshots visually inspected. Ran python -m pytest -q, python -m pip check, and python tests/browser_smoke.py ../heatwise-final-screens --extended. Verified keyboard tab activation, valid and malformed uploads, safe CSV export, official map, missing data and a clean run from the pinned requirements. A formal accessibility audit and Cloud deployment remain unverified.

## HW-SPRINT-002

- HW-005 — Local preflight complete. Verified a clean initial checkout and the unchanged v0.1 tag at `dbe4f19e45b5af54ed31fd1eca66ea883b984d3a`. A filename and size review and pattern scan of 44 reachable Git blobs found no credential-pattern matches or tracked local artifacts. Git author/committer metadata contains a work email. There is no remote, and GitHub CLI reports an invalid credential. The user deferred publication.
- HW-006 — Deferred with HW-005. Hosted startup, interactions and desktop/mobile checks have yet to be performed.

- HW-007 — `a5280b8c244016df83b1fa2e274626334f2c016c`. All 197 unique NTA scores matched NYC Health indicator 2411 and all have official boundaries. Clarified the map, dates and attribution. Fixed uploaded comparisons, vegetation parsing, boolean score coercion and caption contrast. `python -m pytest -q`: 19 passed. Extended local Chrome smoke passed. Axe reported zero automatic violations across six views after fixes, with manual accessibility checks still pending.

- HW-008 — `a782f8fc98cf794ea7459d9fe0b60886071bc989`. Prepared the optional questionnaire, protocol for 3–5 volunteers, de-identified recording plan, and research summary. Dry-ran the Astoria search, comparison reference scores, map join, and CSV task and verified the README link. Volunteer sessions and feedback are pending.

## HW-SPRINT-003

- HW-009 — `6e0458aba249cb206abab295f69778f2d63cac24`. 37 pytest tests passed. Public download returned 262 unique canopy records matching all 262 official boundaries. All 197 scored NTAs have canopy and 65 additional areas have canopy only. City terms are documented and the local snapshot is ignored.

- HW-010 — `3e84be8748ebc8e15c1eefea25f0faa40cb248a4`. 39 pytest tests passed. The locally downloaded paired sample has a 19.67% unweighted canopy median across 197 scored NTAs. Benchmark tests cover missing data and genuine zeros.

- HW-011 — `ffcba665618b59be6340c56c2e37637f8915e33d`. 40 pytest tests passed. The highlight regression checks HVI 4–5, strict below-median canopy, and missing values. Live interface and export regressions are scheduled for HW-013.

- HW-012 — `175a1f5927e7497ead2b72be20c124ea7253ada0`. 41 pytest tests passed. Navigation can reach the community view even after an empty dashboard search. Retained the existing heat dashboard, upload, demo, Compare, Map, Methods and export.

- HW-013 — `bea0fe8afb882b53939bc3aa925610dcee7d92b8`. 45 pytest cases passed; pip check reported no broken requirements. The legacy and new Chrome suites passed, including 390 px viewport checks, tooltip, exact profile values and CSV regression. The live canopy query returned 262 validated rows. Inspected desktop and mobile screenshots.

## HW-SPRINT-004

- HW-014 — `7c0ad12a513fb557fd4b89996e32bf80d8d347e5`. v0.2 had 45 passing tests and a passing browser baseline. With reports, 49 tests passed. Chrome downloaded and parsed two one-page PDFs, including a canopy-only area. The representative Astoria page was rendered with macOS sips and visually checked.

- HW-015 — `42ba4696f971f34d23427e1d7459aafb5d54da10`. 54 pytest tests passed. Chrome at 390 px verified a flagged area, missing HVI context, the cooling resource link, and no horizontal page overflow. Official NYC source links were checked.

- HW-016 — `d7749c7ab3b78ffb8ccd75981935e15aca469793`. 57 pytest tests passed. Tests cover ordered HVI categories, percentage points, ties, missing measures, group medians, and included and excluded counts.

- HW-017 — `c5bd93de8670421a63def4681672abd9fa5da546`. 58 tests passed in a clean environment. Chrome verified research methods and accessible navigation within a 390 px viewport. Existing dashboard and canopy browser suites passed with the updated navigation.

- HW-018 — `fe7aa11859a315fc52d83af556480ed759756a04`. 59 tests passed in a clean Python 3.11 environment. Startup and dependency checks passed. Three Chrome suites passed. All 262 report cases parsed as valid one-page letter PDFs; two were downloaded in Chrome and one inspected visually. Eight axe scans found no automated violations, with some manual checks remaining.

## HW-SPRINT-005

- HW-019 — `e1f02d8002ddfa4840e7bf959c5e42f5a9b19b97`. 59 baseline tests passed and 62 passed with the planner. AppTest verified category changes, edit retention across navigation, unavailable HVI, and explicit reset.

- HW-020 — `503515bee264830b835be8e5b4227717f2543a69`. 63 tests passed. Tests cover category completeness and missing HVI. NYC311 tree and permit guidance, NYC Parks urban forest resources, NYC Health guidance, and the external Cool Options finder were checked.

- HW-021 — `271e5058d0f1e1fcef0dcb4810411ee7d5efb7fe`. 64 tests passed. Chrome at 390 px verified 197 scored map polygons, selected outline, dated canopy and HVI, and direct profile navigation. Council Landsat data remains a separate linked reference because its raster and period differ.

- HW-022 — `985aae9f51f5fdd6606e9953e07cc2b26a475d37`. 67 tests passed, including long content spanning pages, unconfirmed partners, missing values and size limits. Chrome downloaded a two-page edited draft. Both pages were rendered and visually inspected.

- HW-023 — `5407ceafd6164ac2bc114536a33a5ea1b7405579`. 68 tests passed. Chrome at 390 px verified keyboard activation, preselected context, no horizontal overflow, and confirmed reset. Desktop verified edits surviving navigation and the proposal HTTP response, filename and contents. Stable PDF bytes prevent stale media links across reruns.

- HW-024 — `c78d078059912b48b9c883a05e3c083b22bb68ce`. 68 pytest tests passed. Startup and dependency checks passed. The three existing Chrome suites passed, and the final planner browser flow passed twice after adding an explicit prepare step. Reviewed the two-page proposal and desktop/mobile screenshots. Four axe scans reported no automated violations, with manual map checks pending.

## HW-SPRINT-006

- HW-025 — `ef6319992c2e8cb629a957ea4f88d2f1d42ec210`. The v0.4 baseline passed 68 tests and four Chrome suites. The tracker build passed 90 pytest tests, including confirmation, CRUD, round-trip, size, malformed JSON, missing counts and provenance.

- HW-026 — `88dfd78916148d00aa77d029645684ebbcc32fbb`. 93 tests passed. Aggregation tests confirmed known zero versus unknown, coverage counts, filter combinations, grouping, and CSV provenance.

- HW-027 — `49aeb30a2f7bf0b3759e30ff67dc954b33446598`. 94 tests passed. AppTest confirmed that starting from a draft creates no record, rejects unconfirmed save, and records actual counts only after explicit confirmation.

- HW-028 — `a87a81e8aaf80047ef685b2e73d7311b20841664`. 94 pytest tests passed. Chrome verified draft prefill, explicit create, edit, delete, JSON export and invalid/valid restore, filtered CSV, known zero versus unknown, isolated sessions, and keyboard save at 390 px. Six axe scans of the tracker and empty/populated dashboard at 1440 and 390 px found zero WCAG A/AA rule violations. Real volunteer sessions, manual screen-reader review, and physical-device testing are pending.

- HW-029 — `4628f89a9db17f7128faf15b6717b844a54c1961`. Reviewed 206 history blobs with targeted private-key and token patterns. No matches were found. One work email identity and zero remotes were found. Verified ignore rules for local canopy and generated exports. Python 3.11.14, pip check and the local health endpoint passed. Warm local Streamlit RSS measured 176,320 KiB. Exact source reuse, hosting safeguards, work email, and authorization remain publication blockers.

- HW-030 — `2e439c8ec2df232c819ceb3243bef73ffb1fcf02`. 94 pytest tests and all five Chrome suites passed, including extended uploads and the full activity workflow. Six targeted axe scans found no automated violations. Confirmed local startup, pinned dependency consistency, 197 HVI scores joined to the 262-area canopy roster, and reviewed desktop/mobile screenshots. Actual volunteer and hosted testing are pending.

## Post-v0.5 pilot preparation

- HW-031 — `3f402af06a566ea58d1868d7a3342a3ec1c3b557`. On December 12, 2026, `python -m pytest -q` passed 94 tests before and after the change. `HEATWISE_URL=http://127.0.0.1:8785 .venv/bin/python tests/browser_activities.py ../backup-preview-qa` passed. Chrome verified immediate validation, unchanged session records after a malformed file, incoming and replacement counts, an empty backup preview, fresh confirmation after changing backups, and actual replacement. The existing 390 px activity and dashboard workflow passed. Volunteer testing remains pending.

- HW-032 — `365dbf81c61d17be68cb86723bc780034f36a358`. `python -m pytest -q` passed 104 tests, including partial-draft round trips, invalid files, legacy activity backup compatibility, project identity and deduplication. With `HEATWISE_URL=http://127.0.0.1:8786`, `.venv/bin/python tests/browser_activities.py ../editable-project-qa/activities` and `.venv/bin/python tests/browser_planner.py ../editable-project-qa/planner` both passed. Chrome verified rename-stable filtering, download, invalid-file feedback, confirmed reopening in a fresh 390 px session, restored metrics, and the existing proposal PDF workflow. Real volunteer testing remains pending.

- HW-033 — `25848bf3fc3be0d358617bbd8a4da62c0ef75db1`. `python -m pytest -q` passed 106 tests and `python -m pip check` found no broken requirements. Local health returned `ok`. With `HEATWISE_URL=http://127.0.0.1:8788`, ran `.venv/bin/python tests/browser_<suite>.py ../roadmap-qa/final/<suite>` for activities, planner, smoke (with `--extended`), insights, and research. All five passed on the final build. The new Chrome flow verified optional preview text, stale PDF removal when export options change, one-page download, omitted activity descriptions, and 390 px reopen and export. The PDF downloaded by Chrome was rendered with macOS sips and visually inspected. Fixed the long-excerpt pagination regression. The NYC Parks ArcGIS metadata and Streamlit Community Cloud settings were rechecked. Real volunteers and a hosted deployment are still pending.

- HW-034 — `821d379a9dc840ba3589c252efc010c82fef38b8`. 106 pytest tests passed. At port 8789, Chrome extended smoke and research suites passed, covering named suggestions, typed queries, exact NTA selection at 390 px, clearing, CSV, compare, and map.

- HW-035 — `2b5870e2259787a98fa8f5a6df909790974ada46`. 106 pytest tests passed. With HEATWISE_URL=http://127.0.0.1:8794, Chrome extended smoke, planner, and research passed. Checks covered the default collapsed panel, Done, remembered search, full-city reset, 262 reference boundaries behind four filtered HVI areas, blocked street tiles, separately verified live OpenStreetMap tiles, and 390 px map selection. Inspected desktop map captures.

- HW-036 — `d4bf177bb050208e8533d6073896f7a681a6ed45`. 106 pytest tests passed. With HEATWISE_URL=http://192.168.86.58:8796, the extended Chrome smoke suite confirmed a new map session requests street tiles on first open and can switch to its offline reference. Visually confirmed street labels behind the HVI layer.

- HW-005 — Verified the approved repository is private and that the authenticated owner has admin access. Scanned 265 history blobs in preflight for common credentials and private export paths with no matches. After the initial push, verified `main` at `df0c79e8edfa843a08dac38bdf515389c03e705d` and the exact objects of tags `v0.1` through `v0.5` against GitHub. The hosted deployment remains deferred.
