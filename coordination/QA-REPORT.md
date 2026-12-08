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
