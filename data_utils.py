"""Data ingestion and interpretation for HeatWise.

NYC HVI is an ordinal *relative vulnerability* index; it is not a measured
ambient air temperature nor an independent heat prediction.
"""
from __future__ import annotations

import json
from pathlib import Path
import re

import pandas as pd

DATASET_PAGE = "https://a816-dohbesp.nyc.gov/IndicatorPublic/data-features/hvi/"
DATA_DIR = Path(__file__).resolve().parent / "data"
SNAPSHOT_DATE = "2026-12-08"
HVI_YEAR = 2023
SURFACE_TEMP_DATE = "2020-08-27"
BOUNDARY_DATASET_PAGE = "https://data.cityofnewyork.us/d/9nt8-h7nd"
HVI_LEVELS = (1, 2, 3, 4, 5)
NTA_CODE_PATTERN = r"(BX|BK|MN|QN|SI)\d{4}"
BOROUGHS = {
    "BX": "Bronx", "BK": "Brooklyn", "MN": "Manhattan",
    "QN": "Queens", "SI": "Staten Island",
}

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
    score_col = find_column(cols, exact=("hvi", "heat_vulnerability_index", "heat_vulnerability_index_hvi", "heat_vulnerability_index_score", "heat_vulnerability_index_rating"), contains=())
    if score_col is None:
        raise ValueError("No Heat Vulnerability Index (HVI) column found. Expected 'hvi' or a heat_vulnerability_index field.")
    name_col = find_column(cols, exact=("nta_name", "ntaname", "nta2020_name", "neighborhood", "neighborhood_name", "name"), contains=("nta_name", "neighborhood_name", "nta_name_"))
    code_col = find_column(cols, exact=("nta2020", "nta_code", "ntacode", "nta", "nta_2020"), contains=("nta_code", "nta2020"))
    if name_col is None and code_col is None:
        raise ValueError("No neighborhood name or NTA code found. Check the source schema.")
    name = raw[name_col or code_col].astype("string").str.strip()
    if code_col is not None and name_col is not None:
        name = name.mask(name.fillna("").eq(""), raw[code_col].astype("string").str.strip())
    scores = pd.to_numeric(raw[score_col].astype("string"), errors="coerce")
    out = pd.DataFrame({"neighborhood": name, "hvi": scores})
    out = out[out.hvi.isin(HVI_LEVELS) & out.neighborhood.fillna("").ne("")].copy()
    if out.empty:
        raise ValueError("No valid HVI scores from 1 through 5 were found.")
    for target, exact, contains in [
        ("vegetation_pct", ("vegetation_pct", "vegetative_cover", "vegetative_cover_percent", "percent_vegetative_cover", "percent_vegetation", "pct_vegetative_cover", "green_space"), ()),
        ("surface_temp_f", ("surface_temp_f",), ()),
    ]:
        c = find_column(cols, exact, contains)
        if c:
            out[target] = pd.to_numeric(raw.loc[out.index, c], errors="coerce")
    for target, exact in [("latitude", ("latitude", "lat")), ("longitude", ("longitude", "lon", "lng"))]:
        c = find_column(cols, exact)
        if c:
            out[target] = pd.to_numeric(raw.loc[out.index, c], errors="coerce")
    if "vegetation_pct" in out:
        out["vegetation_pct"] = out.vegetation_pct.where(out.vegetation_pct.between(0, 100))
    out["hvi"] = out.hvi.astype(int)
    # A unique neighborhood may appear more than once in an external file.
    out = out.drop_duplicates(subset=["neighborhood"]).sort_values(["hvi", "neighborhood"], ascending=[False, True]).reset_index(drop=True)
    return out


def load_nyc_data(path: Path = DATA_DIR / "nyc-hvi.csv") -> pd.DataFrame:
    """Read the verified NYC Health snapshot using its published field names."""
    required = ["NTACode", "GEONAME", "HVI_RANK", "GREENSPACE", "SURFACE_TEMP"]
    source = pd.read_csv(path, usecols=required).rename(columns={
        "NTACode": "nta_code", "GEONAME": "neighborhood", "HVI_RANK": "hvi",
        "GREENSPACE": "vegetation_pct", "SURFACE_TEMP": "surface_temp_f",
    })
    source["nta_code"] = source.nta_code.astype("string").str.strip().str.upper()
    source["neighborhood"] = source.neighborhood.astype("string").str.strip()
    source["borough"] = source.nta_code.str[:2].map(BOROUGHS)
    source["hvi"] = pd.to_numeric(source.hvi, errors="coerce")
    valid = (
        source.nta_code.str.fullmatch(NTA_CODE_PATTERN, na=False)
        & source.neighborhood.fillna("").ne("")
        & source.hvi.isin(HVI_LEVELS)
    )
    # The source publishes separate GEOCODEs for Kingsbridge-Marble Hill.
    # Collapse identical values for the same NTA; conflicting records are invalid.
    source = source.drop_duplicates()
    if source.empty or not valid.all() or source.nta_code.duplicated().any():
        raise ValueError("NYC HVI snapshot contains invalid or duplicate scored NTA records.")
    source["hvi"] = source.hvi.astype(int)
    vegetation = pd.to_numeric(source.vegetation_pct, errors="coerce")
    source["vegetation_pct"] = vegetation.where(vegetation.between(0, 100))
    temperature = pd.to_numeric(source.surface_temp_f, errors="coerce")
    source["surface_temp_f"] = temperature.where(~temperature.isin([float("inf"), -float("inf")]))
    return source[[
        "nta_code", "neighborhood", "borough", "hvi", "vegetation_pct", "surface_temp_f",
    ]].sort_values(["hvi", "neighborhood"], ascending=[False, True], ignore_index=True)


def load_boundaries(path: Path = DATA_DIR / "nyc-nta.geojson") -> dict:
    with path.open(encoding="utf-8") as stream:
        collection = json.load(stream)
    if not isinstance(collection, dict) or collection.get("type") != "FeatureCollection":
        raise ValueError("NYC boundaries must be a GeoJSON FeatureCollection.")
    features = collection.get("features")
    if not isinstance(features, list) or not features:
        raise ValueError("NYC boundary collection contains no features.")
    codes = set()
    for feature in features:
        try:
            code = feature["properties"]["NTA2020"]
            geometry = feature["geometry"]
            valid = (
                re.fullmatch(NTA_CODE_PATTERN, code)
                and geometry["type"] in {"Polygon", "MultiPolygon"}
                and geometry["coordinates"]
            )
        except (KeyError, TypeError) as exc:
            raise ValueError("NYC boundary has invalid NTA2020 properties or geometry.") from exc
        if not valid or code in codes:
            raise ValueError("NYC boundary has invalid or duplicate NTA2020 properties.")
        codes.add(code)
    return collection


def filter_neighborhoods(data: pd.DataFrame, levels, query: str, boroughs=None) -> pd.DataFrame:
    query = query.strip()
    matches = data.neighborhood.str.contains(query, case=False, regex=False, na=False)
    if "nta_code" in data:
        matches |= data.nta_code.str.contains(query, case=False, regex=False, na=False)
    if boroughs is not None:
        matches &= data.borough.isin(boroughs)
    return data.loc[matches & data.hvi.isin(levels)]


def compare_neighborhoods(data: pd.DataFrame, selected) -> pd.DataFrame:
    key = "nta_code" if "nta_code" in data else "neighborhood"
    return data[data[key].isin(selected)]


def demo_data() -> pd.DataFrame:
    """Entirely fictional data. Names and scores must never be used as findings."""
    return pd.DataFrame({
        "neighborhood": ["Example North", "Example Riverside", "Example Central", "Example East", "Example South", "Example West"],
        "hvi": [5, 4, 3, 2, 1, 4],
    })


def neighborhood_outline(feature: dict) -> tuple[list, list]:
    """Flatten official polygon exteriors with gaps between disconnected parts."""
    geometry = feature["geometry"]
    polygons = [geometry["coordinates"]] if geometry["type"] == "Polygon" else geometry["coordinates"]
    longitude, latitude = [], []
    for polygon in polygons:
        for lon, lat, *_ in polygon[0]:
            longitude.append(lon)
            latitude.append(lat)
        longitude.append(None)
        latitude.append(None)
    return longitude, latitude
