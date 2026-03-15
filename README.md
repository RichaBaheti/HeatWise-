# HeatWise v0.5

HeatWise explores historical heat vulnerability and tree canopy across New York City. Search and filter 197 scored neighborhoods, compare them, explore official boundaries on a map, and download filtered heat records. Use Neighborhood profiles for individual scores, Canopy explorer for the scatterplot and borough summaries, Community Action for sourced ideas, and Reports for printable neighborhood PDFs. Research methods explains the measures and limits. Project Planner turns verified area context into an editable, local community project draft. Activity Tracker records completed work, and Community Impact summarizes self-reported counts from the active session.

## Project verification and pilot

HeatWise verified every displayed score against NYC Health’s published indicator and every scored area against City Planning’s boundaries. A volunteer pilot is prepared to test whether people can find and compare neighborhoods, understand what HVI measures, and interpret the map. The [pilot protocol and optional questionnaire](coordination/PILOT.md) include the tasks, data collection plan, and a short research summary. The [v0.5 pilot extension](coordination/PILOT-V05.md) adds the project-to-activity workflow. Volunteer feedback is pending.

## Run locally

Use Python 3.11. From the repository root:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m canopy
python -m streamlit run app.py --server.address 127.0.0.1
```

On Windows, create the environment with `py -3.11 -m venv .venv` and activate it with `.venv\Scripts\Activate.ps1` in PowerShell. Streamlit prints the local app URL. The canopy download is optional and keeps a validated local copy for offline use. Without it, canopy views request the public NYC Parks service. If that service or a local snapshot fails, the Heat dashboard and historical HVI remain usable.

## Data and interpretation

The default view uses the NYC Health Department’s published 2023 HVI and the Department of City Planning’s 2020 Neighborhood Tabulation Area (NTA) boundaries. The HVI scores and boundaries are bundled. NYC Parks supplies 2021 tree canopy coverage from its 2017–2021 LiDAR analysis. HeatWise pairs the layers by the exact 2020 NTA code, with verified canopy available for all 197 HVI-scored areas when checked. View [source URLs, retrieval date, input years, join method and checksums](data/README.md).

- **HVI is ordinal.** A score of 1 is the lowest relative vulnerability group and 5 is the highest. A one-level increase has no fixed meaning in degrees, probability, or individual risk.
- **The data is historical.** Atmospheric conditions, neighborhood characteristics, and resources change. The displayed surface temperature comes from a satellite observation on August 27, 2020. It describes ground surface conditions.
- **Boundaries are statistical.** NTAs approximate neighborhoods, and a neighborhood-level score can obscure significant variation within it. The map displays scores for the selected NTAs. Areas without a published or matching score are left uncolored.
- **Tree canopy has its own definition.** Canopy is the share of land under tree crowns. NYC’s HVI uses a separate vegetation measure from 2017 that includes trees, shrubs and grass.
- **The benchmark is an unweighted neighborhood median.** It includes scored areas with a canopy value. Each area counts once. The optional highlight identifies HVI 4–5 and canopy strictly below that median, independent of filters. On the verified snapshot the median is 19.67%.
- **The comparison is descriptive.** These historical sources represent different periods. The scatterplot cannot establish cause, show which sites can accommodate trees, or estimate temperature changes from planting.

Use these results to frame questions and discuss priorities with residents. For research, cite the NYC Health Department and the underlying input dates. See the [HVI Explorer](https://a816-dohbesp.nyc.gov/IndicatorPublic/data-features/hvi/) and [City Planning geography catalog](https://data.cityofnewyork.us/d/9nt8-h7nd).

## Reports and community action

Reports are one-page US-letter PDFs generated in memory and downloaded through Streamlit. They use the official directory of 262 NTAs. Select any area by name or code to see available historical measurements, the canopy benchmark, an interpretation, source links, and a generation date. Missing HVI or canopy is labeled unavailable. The NYC benchmark still uses only the areas with both measures.

Community Action offers four ideas with prerequisites, people who could help, and links to the relevant NYC agencies. The optional neighborhood context uses the existing HVI and canopy rule to suggest questions. Use residents' experiences and site checks to guide any proposal.

## Plan a community project

Open **Project Planner** or select **Plan a project for this neighborhood** from a profile. The four starting templates cover shade assessment, tree stewardship and planting feasibility, extreme-heat awareness, and environmental education. Changing the category displays its guidance while keeping your edits. **Apply selected template** replaces the editable text.

Choose a neighborhood, title and goal, then select **Prepare draft proposal** and **Download draft proposal (PDF)**. Edits clear the prepared PDF so the export reflects the current draft. Review the proposal before sharing. The app's historical measures are shown separately from proposed activities, possible partners, and success measures. Partner participation is unconfirmed.

To keep editing across sessions, open **Save or reopen editable project**, select **Prepare editable project file**, and download the JSON. The file includes the draft and activities linked to that project. To reopen it, select the file in the same panel, review the preview, and confirm. Opening replaces the current draft and adds activities from the file. Activities already in the session keep their current edits. Save the edited project again before you close the session. Keep the file private if it contains activity descriptions or project details. HeatWise keeps this work in the local session and in files you explicitly download. Use **Reset options** to start a new draft after confirmation.

On **Overview**, open **Filter neighborhoods** to select a neighborhood, borough, or HVI level. Select **Done** to collapse the controls and keep those filters for the session. **Reset to all NYC** restores the full-city view.

Open **Map** from the Overview tab row. The heat overlay appears over OpenStreetMap streets and place names by default. Gray boundaries show the city even when you filter to a few neighborhoods. Open **Map options** to outline an area, open its profile, or turn off street tiles for an offline view. The [Council’s separate Heat and Cooling Equity work](https://council.nyc.gov/data/heat/) uses historical Landsat land surface temperature at raster scale. HeatWise keeps that source separate from its NTA-based comparisons. See the [v0.4 local volunteer pilot extension](coordination/PILOT-V04.md).

## Record and review completed activities

In **Project Planner**, select **Start activity from this draft** to fill in the neighborhood and link the activity to the project. Renaming a project keeps those links. You can also open **Activity Tracker** directly and enter an optional title. Manually entered titles and older title-only backups retain their original title associations. Add a short description of what happened, enter the applicable counts, confirm that the activity took place, and select **Save activity**. The list supports editing and confirmed deletion. Keep participant names and contact information out of free-text fields.

In **Community Impact**, filter your session's self-reported activity counts by activity type, neighborhood, month, or related project. Charts show categories and recorded months. The neighborhood table and filtered CSV show counts and reporting coverage. Enter zero when you know the count is zero. Leave measures blank when unknown or inapplicable. Unknown values stay blank in the CSV. Participant totals may include repeat attendance. These are activity and participation counts without independent verification.

Activity records are held in the current Streamlit session. To keep a copy, use **Back up or restore activities** and download the JSON. You can restore a valid backup up to 1 MiB and 200 records. After you select a backup, review how many activities it contains and how many it will replace. Confirm the restore only when you are ready to replace the current list. If you select a backup with different contents, review and confirm it again. The dashboard CSV is a summary for analysis and cannot restore editable records. See the [local privacy statement and publication checklist](coordination/LAUNCH-READINESS.md) and [v0.5 release notes](coordination/RELEASE-V05.md).

## Share a project progress report

Open **Project progress report** in Project Planner. The preview shows the project and area, recorded date range, and aggregate counts for activities linked to that project. You can include short excerpts of the objective, proposed activities, and success measures. Review the preview, select **Prepare progress PDF**, then download it. Activity descriptions and individual records are omitted. Counts are self-reported, and the report shows how many records contributed to each measure.

The [volunteer pilot for saved projects](coordination/PILOT-PROJECTS.md) covers reopening drafts and reviewing the report before sharing.

## Upload a CSV

Use `neighborhood` and integer `hvi` from 1 to 5. Optional columns are `vegetation_pct`, `surface_temp_f`, `latitude`, and `longitude`. Use paired decimal-degree coordinates for the optional pin map. Uploads are limited to 10 MB. Rows with missing names, invalid scores, or duplicate names are skipped, and uploaded scores are labeled separately from official NYC scores.

The Fictional demo option provides example names and scores for trying the interface. Filtered exports record the selected data source. Official exports include the HVI year, the satellite surface-temperature observation date, and the snapshot download date.

## Verify locally

```bash
python -m pip check
python -m pytest -q
```

For browser checks, install Playwright in the test environment and use Google Chrome. In one terminal run the app, then run the smoke checks in another:

```bash
python -m streamlit run app.py --server.headless true --server.address 127.0.0.1 --server.port 8766
```

```bash
python -m pip install playwright==1.65.3
python tests/browser_smoke.py /tmp/heatwise-qa --extended
python tests/browser_insights.py /tmp/heatwise-insights
python tests/browser_research.py /tmp/heatwise-research
python tests/browser_planner.py /tmp/heatwise-planner
python tests/browser_activities.py /tmp/heatwise-activities
```

The browser checks use the validated canopy snapshot from `python -m canopy`. Set `HEATWISE_URL` when using a different local port. The test suite reads generated PDFs with pypdf, and a PDF viewer can inspect the downloaded report before printing. See [verification details](coordination/QA-REPORT.md).

## Publication and hosting

v0.5 is a local app release. An approved private GitHub repository preserves the code and release history. Public publication and hosted deployment are deferred. The launch checklist covers source rights, Git author metadata, privacy and security settings, and hosted acceptance tests. [Launch readiness](coordination/LAUNCH-READINESS.md)

## License

The application code is [MIT licensed](LICENSE). See the [source data terms and attribution](data/README.md#tree-canopy) for the NYC Parks layer.
