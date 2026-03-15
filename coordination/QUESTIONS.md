# Open decisions

- HW-005: The user approved the existing Git history, including its recorded work email, for Richa’s private repository. Confirm separately before making that history public.
- HW-006: Public Streamlit deployment needs separate user authorization and access to the approved repository. Hosted acceptance checks remain pending.
- Canopy data for eventual publication: the public ArcGIS item links to NYC.gov terms and lists no separate permissive data license. Before distributing the canopy snapshot or publishing an app using the layer, confirm the permitted use. The local snapshot stays outside Git.

- HW-029 source reuse: Confirm separately whether NYC Parks permits redistribution of the specific 2021 NTA snapshot and whether a hosted app can query and cache the ArcGIS layer, display its values, and include selected values in downloads. Confirm reuse conditions for the exact HVI Explorer and City Planning ArcGIS assets already bundled, or verify equivalent NYC Open Data replacements. See [source and reuse review](LAUNCH-READINESS.md).
- HW-029 hosting: Streamlit Community Cloud documents overrides that enable usage statistics and disable built-in XSRF protection. Choose an approved deployment configuration or host that meets the project's privacy and security requirements before deploying. [Community Cloud limitations](https://docs.streamlit.io/deploy/streamlit-community-cloud/status)
- HW-029 Git identity: Approving publication of the original history would expose the existing work identity. A private identity for future commits would cover those commits only. If exposure is unacceptable, keep publication paused and review separately authorized alternatives. The local release history is preserved.
