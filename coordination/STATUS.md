# Engineering status

- Last completed sprint: HW-SPRINT-006. HW-007 and HW-008 were accepted as locally engineering-complete.
- Local release: v0.5. v0.4 remains tagged at `ca46d392141208321030cecc689947168684a0c8`. v0.3 remains tagged at `deec206e822cda452926906cfb98cdbc155e52c5`. v0.2 remains tagged at `e8aa2064e2139d726ac53ccb933933958d803913`.
- Earlier release: v0.1 preserved at `dbe4f19e45b5af54ed31fd1eca66ea883b984d3a`
- HW-005: Pushed the approved existing history to the [private HeatWise repository](https://github.com/RichaBaheti/HeatWise-). Verified `main` and all five release tags on GitHub. Public publication remains deferred.
- HW-006: Hosted deployment and acceptance checks deferred. HW-029 recorded source reuse, Git email and Community Cloud configuration blockers.
- HW-007 complete: `a5280b8c244016df83b1fa2e274626334f2c016c`. Verified all NYC scores and boundaries, improved chart/map interpretation and accessibility, and fixed uploaded comparisons.
- Verification: 19 pytest cases, extended desktop and mobile Chrome smoke tests, and six axe scans with zero automatic violations. Manual accessibility checks remain.
- HW-008 complete: `a782f8fc98cf794ea7459d9fe0b60886071bc989`. Pilot kit and research summary prepared. Volunteer observations have yet to be collected.
- Pilot readiness verified on 2026-12-08. A fresh local Chrome session with external HTTP requests blocked passed the Astoria search and comparison, official map and score table, and CSV download. The kit uses plain-language prompts, a same-Mac workflow and private de-identified notes.
- Pilot status: the v0.5 local protocol covers the full exploration-to-reporting flow. Real volunteer sessions and findings are pending.

## HW-SPRINT-003

- HW-009 complete: Official tree canopy joined by exact 2020 NTA code and displayed in Compare (`6e0458aba249cb206abab295f69778f2d63cac24`). 37 pytest tests passed. Public download returned 262 unique canopy records matching all 262 official boundaries. All 197 scored NTAs have canopy and 65 additional areas have canopy only. City terms are documented and the local snapshot is ignored.

- HW-010 complete: Neighborhood profile with HVI, verified canopy, benchmark chart and dated HVI inputs (`3e84be8748ebc8e15c1eefea25f0faa40cb248a4`). 39 pytest tests passed. The locally downloaded paired sample has a 19.67% unweighted canopy median across 197 scored NTAs. Benchmark tests cover missing data and genuine zeros.

- HW-011 complete: Filtered scatterplot with an optional high-HVI/low-canopy rule, tooltips and score table (`ffcba665618b59be6340c56c2e37637f8915e33d`). 40 pytest tests passed. The highlight regression checks HVI 4–5, strict below-median canopy, and missing values. Live interface and export regressions are scheduled for HW-013.

- HW-012 complete: Official-data navigation and community guidance (`175a1f5927e7497ead2b72be20c124ea7253ada0`). 41 pytest tests passed. Navigation can reach the community view even after an empty dashboard search. Retained the existing heat dashboard, upload, demo, Compare, Map, Methods and export.

- HW-013 complete: Local v0.2 acceptance complete (`bea0fe8afb882b53939bc3aa925610dcee7d92b8`). 45 pytest cases passed; pip check reported no broken requirements. The legacy and new Chrome suites passed, including 390 px viewport checks, tooltip, exact profile values and CSV regression. The live canopy query returned 262 validated rows. Inspected desktop and mobile screenshots.

## HW-SPRINT-004

- HW-014 complete: US-letter PDF reports for all official NTA codes (`7c0ad12a513fb557fd4b89996e32bf80d8d347e5`). v0.2 had 45 passing tests and a passing browser baseline. With reports, 49 tests passed. Chrome downloaded and parsed two one-page PDFs, including a canopy-only area. The representative Astoria page was rendered with macOS sips and visually checked.

- HW-015 complete: Community Action with four sourced ideas, prerequisites, people and neighborhood context (`42ba4696f971f34d23427e1d7459aafb5d54da10`). 54 pytest tests passed. Chrome at 390 px verified a flagged area, missing HVI context, the cooling resource link, and no horizontal page overflow. Official NYC source links were checked.

- HW-016 complete: Rule-based comparison narratives and borough-by-HVI canopy summaries (`d7749c7ab3b78ffb8ccd75981935e15aca469793`). 57 pytest tests passed. Tests cover ordered HVI categories, percentage points, ties, missing measures, group medians, and included and excluded counts.

- HW-017 complete: Clear navigation, source dates, coverage, and plain-language methodology (`c5bd93de8670421a63def4681672abd9fa5da546`). 58 tests passed in a clean environment. Chrome verified research methods and accessible navigation within a 390 px viewport. Existing dashboard and canopy browser suites passed with the updated navigation.

- HW-018 complete: Local v0.3 acceptance complete (`fe7aa11859a315fc52d83af556480ed759756a04`). 59 tests passed in a clean Python 3.11 environment. Startup and dependency checks passed. Three Chrome suites passed. All 262 report cases parsed as valid one-page letter PDFs; two were downloaded in Chrome and one inspected visually. Eight axe scans found no automated violations, with some manual checks remaining.

## HW-SPRINT-005

- HW-019 complete: Four editable project templates and session-only drafts (`e1f02d8002ddfa4840e7bf959c5e42f5a9b19b97`). 59 baseline tests passed and 62 passed with the planner. AppTest verified category changes, edit retention across navigation, unavailable HVI, and explicit reset.

- HW-020 complete: Category-specific official guidance, feasibility questions and proposed activity metrics (`503515bee264830b835be8e5b4227717f2543a69`). 63 tests passed. Tests cover category completeness and missing HVI. NYC311 tree and permit guidance, NYC Parks urban forest resources, NYC Health guidance, and the external Cool Options finder were checked.

- HW-021 complete: Exact NTA map outlines, accessible point-of-interest selection, and profile navigation (`271e5058d0f1e1fcef0dcb4810411ee7d5efb7fe`). 64 tests passed. Chrome at 390 px verified 197 scored map polygons, selected outline, dated canopy and HVI, and direct profile navigation. Council Landsat data remains a separate linked reference because its raster and period differ.

- HW-022 complete: In-memory letter-size proposal with observations, proposed work and official sources (`985aae9f51f5fdd6606e9953e07cc2b26a475d37`). 67 tests passed, including long content spanning pages, unconfirmed partners, missing values and size limits. Chrome downloaded a two-page edited draft. Both pages were rendered and visually inspected.

- HW-023 complete: Profile-to-plan and community-to-plan transitions, mobile form improvements, and pilot extension (`5407ceafd6164ac2bc114536a33a5ea1b7405579`). 68 tests passed. Chrome at 390 px verified keyboard activation, preselected context, no horizontal overflow, and confirmed reset. Desktop verified edits surviving navigation and the proposal HTTP response, filename and contents. Stable PDF bytes prevent stale media links across reruns.

- HW-024 complete: Local v0.4 verification and release documentation (`c78d078059912b48b9c883a05e3c083b22bb68ce`). 68 pytest tests passed. Startup and dependency checks passed. The three existing Chrome suites passed, and the final planner browser flow passed twice after adding an explicit prepare step. Reviewed the two-page proposal and desktop/mobile screenshots. Four axe scans reported no automated violations, with manual map checks pending.

## HW-SPRINT-006

- HW-025 complete: Session-only activity records, CRUD, and validated JSON restore (`ef6319992c2e8cb629a957ea4f88d2f1d42ec210`). The v0.4 baseline passed 68 tests and four Chrome suites. The tracker build passed 90 pytest tests, including confirmation, CRUD, round-trip, size, malformed JSON, missing counts and provenance.

- HW-026 complete: Filtered self-reported KPIs, category and timeline charts, neighborhood totals, and summary CSV (`88dfd78916148d00aa77d029645684ebbcc32fbb`). 93 tests passed. Aggregation tests confirmed known zero versus unknown, coverage counts, filter combinations, grouping, and CSV provenance.

- HW-027 complete: Planner prefill and related-project dashboard filter while retaining independent tracking (`49aeb30a2f7bf0b3759e30ff67dc954b33446598`). 94 tests passed. AppTest confirmed that starting from a draft creates no record, rejects unconfirmed save, and records actual counts only after explicit confirmation.

- HW-028 complete: Plain-language pilot protocol, clearer activity selection and navigation, and verified desktop and mobile workflows (`a87a81e8aaf80047ef685b2e73d7311b20841664`). 94 pytest tests passed. Chrome verified draft prefill, explicit create, edit, delete, JSON export and invalid/valid restore, filtered CSV, known zero versus unknown, isolated sessions, and keyboard save at 390 px. Six axe scans of the tracker and empty/populated dashboard at 1440 and 390 px found zero WCAG A/AA rule violations. Real volunteer sessions, manual screen-reader review, and physical-device testing are pending.

- HW-029 complete: Local privacy and attribution statement, release checklists, and documented publication blockers (`4628f89a9db17f7128faf15b6717b844a54c1961`). Reviewed 206 history blobs with targeted private-key and token patterns. No matches were found. One work email identity and zero remotes were found. Verified ignore rules for local canopy and generated exports. Python 3.11.14, pip check and the local health endpoint passed. Warm local Streamlit RSS measured 176,320 KiB. Exact source reuse, hosting safeguards, work email, and authorization remain publication blockers.

- HW-030 complete: Local v0.5 regression, evidence, user documentation and release notes (`2e439c8ec2df232c819ceb3243bef73ffb1fcf02`). 94 pytest tests and all five Chrome suites passed, including extended uploads and the full activity workflow. Six targeted axe scans found no automated violations. Confirmed local startup, pinned dependency consistency, 197 HVI scores joined to the 262-area canopy roster, and reviewed desktop/mobile screenshots. Actual volunteer and hosted testing are pending.
- Next: Run the first local volunteer session. HW-005 and HW-006 remain deferred until rights, Git privacy, hosting safeguards, and publication authorization are resolved.

## Post-v0.5 pilot preparation

- HW-031 complete: Validate backups when selected and show the incoming and current record counts before confirmation (`3f402af06a566ea58d1868d7a3342a3ec1c3b557`). Changing the file contents requires fresh confirmation. 94 pytest tests and the local desktop and 390 px Chrome activity workflow passed.
- Next: Run the first real local volunteer session, including the backup preview, and record anonymous observations. Publication and hosting remain deferred.

- HW-032 complete: Editable local project JSON includes the draft and its linked activities (`365dbf81c61d17be68cb86723bc780034f36a358`). Reopening restores editable fields and adds activities without overwriting existing activity edits. Stable project IDs preserve links after renaming, and older activity backups can still be opened. 104 pytest tests and both Chrome workflow suites passed.
- Next: Run the first local volunteer session, including saving and reopening an editable project. Publication and hosting remain deferred.

- HW-033 complete: One-page local project progress PDF with preview, optional draft excerpts, and coverage for self-reported counts (`25848bf3fc3be0d358617bbd8a4da62c0ef75db1`). The updated anonymous pilot ties together exploration, rename, editable reopen, and report export. All 106 pytest tests and five Chrome suites passed.
- Next: Run the first volunteer session using PILOT-PROJECTS.md and use actual findings to prioritize fixes. Public release requires the unresolved source reuse, Git metadata, repository access, and hosting decisions plus explicit authorization.

- HW-034 complete: Official dashboard neighborhood and NTA search now suggests matching areas (`821d379a9dc840ba3589c252efc010c82fef38b8`). Existing partial search and clearing are retained. 106 pytest tests and Chrome smoke and research suites passed.

- HW-035 complete: The overview starts with all NYC scores and a collapsed filter panel. Filter selections remain available across views in the current browser session. The map keeps a bundled reference layer for all 262 NYC statistical areas and offers optional online streets (`2b5870e2259787a98fa8f5a6df909790974ada46`). 106 pytest tests and the Chrome smoke, planner, and research suites passed.

- HW-036 complete: The official map opens with OpenStreetMap streets and place names enabled, with a local boundary-only option (`d4bf177bb050208e8533d6073896f7a681a6ed45`). 106 pytest tests and the extended Chrome smoke suite passed.
