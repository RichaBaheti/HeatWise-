# Decisions

- 2026-12-08 — Use the extracted starter in work/heatwise as the continuing checkout. The supplied archive contained no Git metadata, so local history begins on main. This preserves the supplied source and uses the existing Streamlit stack.

- 2026-12-08 — Bundle the verified NYC Health CSV and City Planning boundary snapshot for deterministic, offline use. The starter's Socrata request returned HTTP 503. Preserve both official artifacts and join by 2020 NTA code. Collapse the two identical display records for the borough-spanning BX0802 and reject conflicting duplicates.

- 2026-12-08 — Use official NTA polygons for the NYC map, with numeric labels and a tabular equivalent. Keep upload and demo modes from the starter, label their provenance, and remove fictional surface temperature and coordinate fields from the demo.

- 2026-12-08 — Preserve the v0.1 release tag and existing history. Continue local sprint work while repository publication and hosted deployment are deferred.
- 2026-12-08 — Distinguish the 2023 HVI indicator year, 2020 boundary geography, underlying observation dates and snapshot download date in the app and exports. Use a text map legend and retain a table with the same values. Treat the volunteer pilot as usability feedback on the app.

- 2026-12-08 — Use NYC Parks' published 2021 canopy percentage, joined by exact 2020 NTA code. Keep the downloaded snapshot local and provide a documented public-service fetch. Attribute the three publishers and keep source data terms separate from the app license.

- 2026-12-08 — Generate letter-size research PDFs in memory with ReportLab and vector bars. The Streamlit download requires no browser printing or external renderer. Reports use the complete City Planning NTA directory, so a report can include canopy without an HVI score. The benchmark still uses the scored areas with both measures.

- 2026-12-08 — Keep planner edits in Streamlit session memory under keys separate from view widgets. Changing the category preserves the text until the user applies a template. There is no account, draft import, database, or external submission.

- 2026-12-08 — Keep the NYC Council Landsat view as a linked reference. Its raster measurements, time range, and geographic units differ from HeatWise's statistical areas.
- 2026-12-08 — Require preparation before a proposal download. The prepared PDF is held in the active session and cleared when draft fields change. Source observations are checked again before offering the prepared file. This avoids serving a previous draft after a navigation or widget rerun.

- 2026-12-08 — Store completed activities in active Streamlit session memory only. A versioned JSON backup is the round-trip format. Validate all rows before replacing the current list. Keep missing counts distinct from true zeros and preserve self-reported provenance.

## HW-SPRINT-006

- User-confirmed activities live in an isolated Streamlit session. The JSON backup is the editable restore format, and restoring replaces the current list only after validation and confirmation. The dashboard CSV contains filtered neighborhood counts and no project or activity text.
- Planned quantities stay in the planner. A draft supplies only its project title and neighborhood, and users explicitly record what happened. The tracker labels every record self-reported.
- Local v0.5 can be released independently of a public launch. Any later launch depends on data rights for the actual source assets, an author-metadata decision, and an approved hosting setup that meets privacy and security requirements. See [launch readiness](LAUNCH-READINESS.md).
