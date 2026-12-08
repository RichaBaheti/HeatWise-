# 🌳 HeatWise — Neighborhood Heat Vulnerability Explorer

An interactive, open-source environmental data app for exploring **neighborhood heat vulnerability** and informing community discussions about shade, greenery, and heat resilience.

**Status:** Functional MVP. The official NYC data source loads at runtime; a clearly labeled fictional demo is available offline. This is a research/education tool, not a heat forecast.

## Run locally

1. Install [Python 3.11](https://www.python.org/downloads/).
2. Open a terminal in this project folder.
3. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   # macOS / Linux
   source .venv/bin/activate
   # Windows PowerShell: .venv\Scripts\Activate.ps1
   ```
4. Install requirements and launch:

   ```bash
   pip install -r requirements.txt
   streamlit run app.py
   ```

A browser window will open at `http://localhost:8501`.

## What it does

- Loads public **NYC Heat Vulnerability Index Rankings** using NYC Open Data's Socrata endpoint.
- Filters and searches neighborhood scores (1–5).
- Compares neighborhoods in interactive charts.
- Downloads filtered results as CSV.
- Accepts user CSV files (`neighborhood`, `hvi`, optionally `vegetation_pct`, `surface_temp_f`, `latitude`, `longitude`).
- Shows a location map **only** when real/source-provided coordinates are available; it never geocodes or invents coordinates.
- Provides an explicitly fictional offline demo for testing.

## Data

**Official source:** [NYC Open Data — Heat Vulnerability Index Rankings](https://data.cityofnewyork.us/Health/Heat-Vulnerability-Index-Rankings/4mhf-duep) (dataset ID `4mhf-duep`). The data is collected across different historical years. Live fetching means updated access to the published **historical dataset**, not real-time heat observations.

**Definition:** HVI 1 = lowest relative heat vulnerability; HVI 5 = highest. Higher HVI is not a forecast or a measured Fahrenheit value. Different input variables are part of the original published index; HeatWise does **not** calculate a new risk score. Read [NYC's interactive HVI explanation](https://a816-dohbesp.nyc.gov/IndicatorPublic/data-features/hvi/).

### CSV format

```csv
neighborhood,hvi,vegetation_pct,surface_temp_f,latitude,longitude
Example North,5,9,105,40.82,-73.93
Example South,1,47,91,40.68,-73.99
```

**These example values are fabricated, not research findings.** For real analyses, cite the provenance, year, definition, coordinate representation, and uncertainty of every field.

### Known limitations

- HVI is an ordinal, relative measure. Do not treat a one-point difference as a fixed change in temperature or risk.
- Source factors reflect different years and may not describe current street-level conditions.
- NYC heat vulnerability is not automatically generalizable to New Jersey or other cities.
- Uploaded coordinates produce point markers, not geospatial neighborhood polygon boundaries.
- Tree canopy and vegetation are different measures. If the source reports vegetation cover, do not label it tree canopy.
- HVI includes social vulnerability: avoid presenting neighborhood rankings as value judgments about residents.
- There is no experimentally validated tree-planting or temperature-reduction prediction in this MVP.

## Run tests

```bash
python -m pytest -q
```

## Deploy free with Streamlit Community Cloud

1. Push this folder to a **public GitHub repository**.
2. Go to https://share.streamlit.io/ and choose **Create app**.
3. Select your repository, branch `main`, entrypoint `app.py`.
4. Deploy and add your deployment URL to this README.

## GitHub upload

From this folder:

```bash
git init
git add .
git commit -m "Build HeatWise neighborhood heat explorer MVP"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/heatwise.git
git push -u origin main
```

Create the empty `heatwise` repository on GitHub before running the final three commands. If GitHub prompts for authorization, use the supported Git credential flow rather than putting passwords into code.

## Next 15 days

- Days 1–3: Verify official source fields and document provenance; test real API connectivity.
- Days 4–6: Add actual NYC NTA geographic boundaries with accurate join keys.
- Days 7–9: Improve comparison views, accessibility, and mobile layout.
- Days 10–12: Interview students/residents about usefulness, and run a small feedback survey.
- Days 13–15: Fix discovered issues, deploy publicly, publish screenshots and write a **truthful** impact report.

## License

MIT (see `LICENSE`). The MIT code license does not override any attribution or usage conditions attached to third-party data.
