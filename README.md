# HeatWise v0.1

HeatWise explores the NYC Health Department’s Heat Vulnerability Index (HVI) by neighborhood. Search and filter 197 scored neighborhoods, compare scores and environmental characteristics, explore official boundaries on an interactive map, and download filtered rows as CSV.

## Project verification and pilot

HeatWise verified every displayed score against NYC Health’s published indicator and every scored area against City Planning’s boundaries. A volunteer pilot is prepared to test whether people can find and compare neighborhoods, understand what HVI measures, and interpret the map. The [pilot protocol and optional questionnaire](coordination/PILOT.md) include the tasks, data collection plan, and a short research summary. Volunteer feedback is pending.

## Run locally

Use Python 3.11. From the repository root:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

On Windows, create the environment with `py -3.11 -m venv .venv` and activate it with `.venv\Scripts\Activate.ps1` in PowerShell. Streamlit prints the local app URL.

## Data and interpretation

The default view uses the NYC Health Department’s published 2023 HVI and the Department of City Planning’s 2020 Neighborhood Tabulation Area (NTA) boundaries. The datasets are bundled and work without a runtime data API. View [source URLs, retrieval date, input years, join method and checksums](data/README.md).

- **HVI is ordinal.** A score of 1 is the lowest relative vulnerability group and 5 is the highest. A one-level increase has no fixed meaning in degrees, probability, or individual risk.
- **The data is historical.** Atmospheric conditions, neighborhood characteristics, and resources change. The displayed surface temperature comes from a satellite observation on August 27, 2020. It describes ground surface conditions.
- **Boundaries are statistical.** NTAs approximate neighborhoods, and a neighborhood-level score can obscure significant variation within it. The map displays scores for the selected NTAs. Areas without a published or matching score are left uncolored.
- **Inputs overlap with the score.** Vegetation is one of the index inputs. A comparison involving vegetation cannot establish a causal effect.

Use these results to frame questions and discuss priorities with residents. For research, cite the NYC Health Department and the underlying input dates. See the [HVI Explorer](https://a816-dohbesp.nyc.gov/IndicatorPublic/data-features/hvi/) and [City Planning geography catalog](https://data.cityofnewyork.us/d/9nt8-h7nd).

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
```

See [verification details](coordination/QA-REPORT.md).

## Deploy to Streamlit Community Cloud

After publication is approved and the repository is connected to GitHub, create a Community Cloud app from the repository’s `main` branch. Set the entrypoint to `app.py` and select Python 3.11 in Advanced settings. The root `requirements.txt`, `.streamlit/config.toml` and `data/` must be included. The app requires no secrets. After deployment, check the 197-row dashboard, map, and a filtered CSV download in the hosted app. [Streamlit deployment guide](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy)

## License

The application code is [MIT licensed](LICENSE). Source data retains its publisher attribution.
