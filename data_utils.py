"""Data ingestion and interpretation for HeatWise.

NYC HVI is an ordinal *relative vulnerability* index; it is not a measured
ambient air temperature nor an independent heat prediction.
"""
from __future__ import annotations

import re
import pandas as pd
import requests

SOCRATA_URL = "https://data.cityofnewyork.us/resource/4mhf-duep.json"
DATASET_PAGE = "https://data.cityofnewyork.us/Health/Heat-Vulnerability-Index-Rankings/4mhf-duep"

def normalize(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", str(text).strip().lower()).strip("_")


def find_column(columns, exact=(), contains=()):
    cols = list(columns)
    normalized = {c: normalize(c) for c in cols}
    for name in exact:
        for c, n in normalized.items():
            if n == name:
                return c
    for term in contains:
        for c, n in normalized.items():
            if term in n:
                return c
    return None


def prepare_hvi(raw: pd.DataFrame) -> pd.DataFrame:
    """Normalize common NYC Open Data field names, fail explicitly on ambiguity."""
    if raw.empty:
        raise ValueError("The dataset returned no rows.")
    cols = raw.columns
    score_col = find_column(cols, exact=("hvi", "heat_vulnerability_index", "heat_vulnerability_index_hvi", "heat_vulnerability_index_score", "heat_vulnerability_index_rating"), contains=("heat_vulnerability_index",))
    if score_col is None:
        raise ValueError("No Heat Vulnerability Index (HVI) column found. Expected 'hvi' or a heat_vulnerability_index field.")
    name_col = find_column(cols, exact=("nta_name", "ntaname", "nta2020_name", "neighborhood", "neighborhood_name", "name"), contains=("nta_name", "neighborhood_name", "nta_name_"))
    code_col = find_column(cols, exact=("nta2020", "nta_code", "ntacode", "nta", "nta_2020"), contains=("nta_code", "nta2020"))
    if name_col is None and code_col is None:
        raise ValueError("No neighborhood name or NTA code found. Check the source schema.")
    name = raw[name_col].astype(str).str.strip() if name_col else raw[code_col].astype(str).str.strip()
    if code_col is not None and name_col is not None:
        name = name.mask(name.isin(["", "nan", "None"]), raw[code_col].astype(str))
    scores = pd.to_numeric(raw[score_col], errors="coerce")
    out = pd.DataFrame({"neighborhood": name, "hvi": scores})
    out = out[out.hvi.between(1, 5) & out.neighborhood.ne("") & out.neighborhood.ne("nan")].copy()
    if out.empty:
        raise ValueError("No valid HVI scores from 1 through 5 were found.")
    for target, exact, contains in [
        ("vegetation_pct", ("vegetative_cover", "vegetative_cover_percent", "percent_vegetative_cover", "percent_vegetation", "pct_vegetative_cover", "green_space"), ("vegetative_cover", "vegetation_percent", "vegetation_pct")),
        ("surface_temp_f", ("surface_temperature", "average_surface_temperature", "avg_surface_temperature", "surface_temp_f"), ("surface_temperature", "surface_temp")),
    ]:
        c = find_column(cols, exact, contains)
        if c:
            out[target] = pd.to_numeric(raw.loc[out.index, c], errors="coerce")
    for target, exact in [("latitude", ("latitude", "lat")), ("longitude", ("longitude", "lon", "lng"))]:
        c = find_column(cols, exact)
        if c:
            out[target] = pd.to_numeric(raw.loc[out.index, c], errors="coerce")
    out["hvi"] = out.hvi.astype(int)
    # A unique neighborhood may appear more than once in an external file.
    out = out.drop_duplicates(subset=["neighborhood"]).sort_values(["hvi", "neighborhood"], ascending=[False, True]).reset_index(drop=True)
    return out


def fetch_nyc_data(limit: int = 3000) -> pd.DataFrame:
    response = requests.get(SOCRATA_URL, params={"$limit": limit}, timeout=20, headers={"User-Agent": "HeatWise-Educational/1.0"})
    response.raise_for_status()
    return prepare_hvi(pd.DataFrame(response.json()))


def demo_data() -> pd.DataFrame:
    """Entirely fictional data. Names and scores must never be used as findings."""
    return pd.DataFrame({
        "neighborhood": ["Example North", "Example Riverside", "Example Central", "Example East", "Example South", "Example West"],
        "hvi": [5, 4, 3, 2, 1, 4],
        "vegetation_pct": [9, 17, 26, 35, 47, 20],
        "surface_temp_f": [105, 101, 98, 94, 91, 100],
        "latitude": [40.82, 40.79, 40.75, 40.72, 40.68, 40.76],
        "longitude": [-73.93, -73.98, -73.95, -73.88, -73.99, -74.02]
    })
