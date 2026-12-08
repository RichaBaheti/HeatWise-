# HeatWise v0.4

HeatWise explores historical heat vulnerability and tree canopy across New York City. Search and filter 197 scored neighborhoods, compare them, explore official boundaries on a map, and download filtered heat records. Use Neighborhood profiles for individual scores, Canopy explorer for the scatterplot and borough summaries, Community Action for sourced ideas, and Reports for printable neighborhood PDFs. Research methods explains the measures and limits. Project Planner turns verified area context into an editable, local community project draft.

## Project verification and pilot

HeatWise verified every displayed score against NYC Health’s published indicator and every scored area against City Planning’s boundaries. A volunteer pilot is prepared to test whether people can find and compare neighborhoods, understand what HVI measures, and interpret the map. The [pilot protocol and optional questionnaire](coordination/PILOT.md) include the tasks, data collection plan, and a short research summary. Volunteer feedback is pending.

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

Choose a neighborhood, title and goal, then select **Prepare draft proposal** and **Download draft proposal (PDF)**. Edits clear the prepared file so the export reflects the current draft. Review the proposal before sharing. The app's historical measures are shown separately from proposed activities, possible partners, and success measures. Partner participation is unconfirmed. Drafts are kept in the active Streamlit session, without accounts, file storage or a database. Closing the session ends editable access. The PDF is a shareable document. Use **Reset options** to discard your draft after confirmation.

On the HVI map, use the neighborhood picker to outline a visible area and open its profile. The [Council’s separate Heat and Cooling Equity work](https://council.nyc.gov/data/heat/) uses historical Landsat land surface temperature at raster scale. HeatWise keeps that source separate from its NTA-based comparisons. See the [v0.4 local volunteer pilot extension](coordination/PILOT-V04.md).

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
```

The browser checks use the validated canopy snapshot from `python -m canopy`. Set `HEATWISE_URL` when using a different local port. The test suite reads generated PDFs with pypdf, and a PDF viewer can inspect the downloaded report before printing. See [verification details](coordination/QA-REPORT.md).

## Deploy to Streamlit Community Cloud

After publication is approved, canopy data terms are reviewed, and the repository is connected to GitHub, create a Community Cloud app from the repository’s `main` branch. Set the entrypoint to `app.py` and select Python 3.11 in Advanced settings. The root `requirements.txt`, `.streamlit/config.toml` and `data/` must be included. The app requires no secrets. After deployment, check the 197-row dashboard, map, filtered CSV download, profile and canopy explorer in the hosted app. [Streamlit deployment guide](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy)

## License

The application code is [MIT licensed](LICENSE). See the [source data terms and attribution](data/README.md#tree-canopy) for the NYC Parks layer.
