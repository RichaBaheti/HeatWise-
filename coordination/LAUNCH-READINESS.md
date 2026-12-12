# HeatWise v0.5 launch readiness

Reviewed December 8, 2026. The release is for local use. GitHub publication and public hosting each require explicit authorization. The rights questions below remain open.

## Privacy for local use

Run the app on `127.0.0.1`. Activity records and project drafts are held in the local Streamlit session. HeatWise has no activity database or accounts and adds no analytics. Local Streamlit usage statistics are disabled. Closing or restarting the session can end access to its records. A separate browser session starts with its own empty list.

Save a JSON backup explicitly if you want to keep editing your records. It contains descriptions, project titles, and user-entered counts. Store it outside Git, shared folders, and cloud-synced locations if it contains information you want to keep private. Restoring accepts only a validated backup up to 1 MiB and 200 records, and replaces the current list after confirmation. The dashboard CSV includes filtered neighborhood counts and coverage, with blank fields for unknown counts. Leave names, contacts, and other personal information out of text fields. The app cannot determine whether free text identifies someone.

Canopy views may request public NYC Parks data if a local snapshot is unavailable. A map basemap may also contact its tile provider. These requests do not send activity descriptions or totals. Local pilot notes and exercise downloads should stay outside the repository.

## Source and reuse review

| Source | Evidence and attribution | Publication decision |
| --- | --- | --- |
| NYC Department of Health and Mental Hygiene, 2023 Heat Vulnerability Index | The bundled CSV was retrieved from the official HVI Explorer. NYC Open Data also lists the HVI rankings. The Open Data public policies make portal datasets available without registration or a license requirement, subject to applicable NYC.gov and data-agency terms. [Explorer source](https://a816-dohbesp.nyc.gov/IndicatorPublic/data-features/hvi/hvi-nta-2020.csv) · [Open Data record](https://data.cityofnewyork.us/Health/Heat-Vulnerability-Index-Rankings/4mhf-duep) · [Open Data public policies](https://cityofnewyork.github.io/opendatatsm/publicpolicies.html) | Verify reuse for the Explorer download or switch to the portal asset after comparing all keys and values. The Apache-2.0 license on NYC Health’s separate indicator repository applies to that repository. [Indicator repository](https://github.com/nychealth/EHDP-data) |
| NYC Department of City Planning, 2020 Neighborhood Tabulation Areas | Cite the agency, geography vintage, and local normalization. The tracked boundaries and names were obtained from the City Planning ArcGIS service listed in the data manifest. [State of the data and transformations](../data/README.md) · [Open Data catalog](https://data.cityofnewyork.us/d/9nt8-h7nd) | Confirm reuse of the ArcGIS distribution and its version, or use the corresponding Open Data distribution and check geometry, roster, and exact NTA joins. |
| NYC Parks, 2021 tree canopy from 2017–2021 LiDAR | The public ArcGIS item points to NYC.gov terms and supplies no separate permissive data license. Cite NYC Parks and the specific layer. [ArcGIS item metadata](https://www.arcgis.com/sharing/rest/content/items/33f084d23bb540259f53e6c25d2cd4e7?f=pjson) · [Feature layer](https://services3.arcgis.com/xJHn8F2NTtwCMFtX/ArcGIS/rest/services/StoryMapCanopy2021/FeatureServer/1) · [NYC.gov terms](https://www.nyc.gov/main/terms-of-use) | Clarify separate permissions for redistributing a validated snapshot and for a hosted app querying, caching, displaying and exporting selected values. The snapshot stays local and ignored by Git. |

The attribution and snapshot manifest records dates, sources, geometry, and transformations. The project code license does not determine the rights for third-party data. The 2023 HVI is an ordinal historical index, and the 2021 canopy estimates describe the share of land under tree crowns.

## Repository publication checklist

- [x] Review reachable history for common private keys and tokens. The targeted blob scan found no matches. Review tracked paths and ignore rules for local caches, environments, exports, and the canopy snapshot.
- [x] Check author and committer metadata. One work identity is present in reachable history. No Git remote was configured at the review.
- [ ] Decide whether exposing the existing author and committer address is acceptable. Changing the address for future commits leaves existing history unchanged. If public exposure is unacceptable, keep publication deferred while choosing an explicitly approved alternative. Preserve existing tags and commits.
- [ ] Resolve source and hosting issues, approve the destination GitHub repository and visibility, confirm authenticated access, and approve a push separately.
- [ ] Recheck the exact release history and generated files before any authorized push.

## Deployment checklist

- [x] Review Streamlit Community Cloud deployment and dependency requirements. Use `app.py`, a pinned environment, and Python 3.11. Application requirements are pinned, with no new dependency in v0.5. Community Cloud runs Linux and needs GitHub repository access. [Deploy an app](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy) · [App dependencies](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/app-dependencies)
- [x] Review data access and caching. The official HVI and NTA inputs are bundled. The source loader can use a validated ignored local canopy file or request the public service. The canopy cache refreshes after an hour. Requests use a four-second connect timeout and eight-second read timeout. When canopy is unavailable, HVI remains usable and canopy views show unavailable data. PDF, JSON, and CSV exports are generated on request or from current session data without a shared results store.
- [ ] Resolve Community Cloud overrides for usage statistics and XSRF protection before choosing a host. The documented settings conflict with the local privacy and security configuration. [Community Cloud configuration](https://docs.streamlit.io/deploy/streamlit-community-cloud/status)
- [ ] Validate the supported memory budget with cold and warm renders, concurrent sessions, and downloads. The boundary map and scientific libraries are the largest likely contributors. One warm macOS Streamlit process used 176,320 KiB RSS (about 172 MiB) during local QA, excluding Chrome. The peak and hosted capacity remain unmeasured. [Community Cloud resource limits](https://docs.streamlit.io/deploy/streamlit-community-cloud/manage-your-app)
- [ ] Once authorized and all blockers are resolved, verify startup, official-source access and outage fallback, maps, filters, comparison, PDF/CSV/JSON downloads, independent browser sessions, and desktop/mobile layout on the actual hosted URL.

## Accessibility and known issues

Completed internal QA is recorded in [QA-SUMMARY.md](QA-SUMMARY.md). Physical mobile devices, screen readers, full focus order, map canvas behavior and contrast over live basemaps still need manual checks. Use the tables and neighborhood picker to read data without interpreting the map. A new activity session starts empty. Counts may be incomplete and participant counts may include repeat attendance. The activity tracker provides no independent verification. Real volunteer sessions remain pending.

## Roadmap preflight

On December 12, 2026, the NYC Parks ArcGIS item still listed public access and linked to NYC.gov terms for license information. No separate snapshot redistribution or hosted-use permission was established. Streamlit Community Cloud still documents overrides for usage statistics and XSRF protection. The local checkout has no configured Git remote. [ArcGIS item metadata](https://www.arcgis.com/sharing/rest/content/items/33f084d23bb540259f53e6c25d2cd4e7?f=pjson) · [Community Cloud configuration](https://docs.streamlit.io/deploy/streamlit-community-cloud/status)

Editable project JSON can contain full drafts and linked activity descriptions. Project progress PDFs contain the project title, neighborhood, recorded date range, and aggregate counts. Draft excerpts are optional. Check the preview before sharing. Both downloads are explicit, generated in memory, and ignored by Git when saved under their suggested filenames. Include JSON reopen, session isolation, and the PDF preview and download in eventual hosted acceptance tests.
