# QA summary

- HW-001 — `b8dd622252e5175c07f8360f82d7a15e7a7a67d6`. ZIP integrity passed (`unzip -t`). `python -m pytest -q`: 4 passed. `python -m pip check`: no broken requirements. Headless Streamlit on 127.0.0.1:8765 returned HTTP health `ok`. AppTest checked the simulated official-source error and six-row demo. Sandbox network approval was needed for package downloads and the localhost socket.

- HW-002 — `1f0b59780fa3cfa22c9937d0dea4f14f4ab4c9d1`. python -m pytest -q: 14 passed. Direct city downloads and snapshot-to-boundary join verified. The source has 198 rows and 197 distinct scored NTAs. All 197 join to City Planning polygons. A test exposed the duplicate source GEOCODE for Kingsbridge-Marble Hill. Matching values now collapse; conflicting duplicate data is rejected. AppTest checked official load and missing-snapshot recovery.

- HW-003 — `56524970ad2a47ef93c0cce0e261819d612e7e24`. python -m pytest -q: 14 passed. Local Chrome desktop and 390 px mobile checks passed. Chrome verified literal search, the four-row Astoria CSV with provenance, two-neighborhood comparison, empty state, MapLibre canvas with 197 locations, mapped scores table, mobile NTA lookup and Methods navigation. Desktop overview and map screenshots were visually inspected.
