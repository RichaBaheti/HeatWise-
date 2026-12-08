# Decisions

- 2026-12-08 — Use the extracted starter in work/heatwise as the continuing checkout. The supplied archive contained no Git metadata, so local history begins on main. This preserves the supplied source and uses the existing Streamlit stack.

- 2026-12-08 — Bundle the verified NYC Health CSV and City Planning boundary snapshot for deterministic, offline use. The starter's Socrata request returned HTTP 503. Preserve both official artifacts and join by 2020 NTA code. Collapse the two identical display records for the borough-spanning BX0802 and reject conflicting duplicates.

- 2026-12-08 — Use official NTA polygons for the NYC map, with numeric labels and a tabular equivalent. Keep upload and demo modes from the starter, label their provenance, and remove fictional surface temperature and coordinate fields from the demo.
