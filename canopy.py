"""Validate NYC Parks' 2021 tree canopy coverage and join it by 2020 NTA code."""
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd
import requests

from data_utils import DATA_DIR, NTA_CODE_PATTERN

CANOPY_YEAR = 2021
CANOPY_LAYER = "https://services3.arcgis.com/xJHn8F2NTtwCMFtX/ArcGIS/rest/services/StoryMapCanopy2021/FeatureServer/1"
CANOPY_SNAPSHOT = DATA_DIR / "nyc-canopy-2021.local.csv"
SOURCE_FIELDS = ("NTA_ID", "CanCov", "NTA_Acres", "Can_Current_Acres")


def prepare_canopy(raw: pd.DataFrame) -> pd.DataFrame:
    """Keep published percentages, with null coverage distinct from zero."""
    if raw.empty or not set(SOURCE_FIELDS).issubset(raw.columns):
        raise ValueError("The canopy dataset is empty or has unexpected columns.")
    data = raw[list(SOURCE_FIELDS)].copy()
    data["NTA_ID"] = data.NTA_ID.astype("string").str.strip().str.upper()
    if not data.NTA_ID.str.fullmatch(NTA_CODE_PATTERN, na=False).all() or data.NTA_ID.duplicated().any():
        raise ValueError("The canopy dataset has invalid or duplicate 2020 NTA codes.")
    for field, minimum, maximum in (
        ("CanCov", 0, 100), ("NTA_Acres", 0, float("inf")), ("Can_Current_Acres", 0, float("inf")),
    ):
        numbers = pd.to_numeric(data[field].astype("string"), errors="coerce")
        invalid = data[field].notna() & (numbers.isna() | ~numbers.between(minimum, maximum) | numbers.eq(float("inf")))
        if invalid.any():
            raise ValueError(f"The canopy dataset has invalid values in {field}.")
        data[field] = numbers.astype("float64")
    if (data.Can_Current_Acres > data.NTA_Acres).any():
        raise ValueError("The reported canopy acres exceed the neighborhood land area.")
    if (data.NTA_Acres.eq(0) & data.CanCov.gt(0)).any():
        raise ValueError("Positive canopy coverage requires a positive land area.")
    measured = data.dropna()
    measured = measured[measured.NTA_Acres.gt(0)]
    area_pct = 100 * measured.Can_Current_Acres / measured.NTA_Acres
    # The layer rounds all three source fields to two decimals.
    rounding_tolerance = 0.0051 + 1.01 / measured.NTA_Acres
    if (measured.CanCov.sub(area_pct).abs() > rounding_tolerance).any():
        raise ValueError("Canopy coverage does not agree with the published area fields.")
    return data.sort_values("NTA_ID", ignore_index=True)


def fetch_canopy() -> pd.DataFrame:
    response = requests.get(
        f"{CANOPY_LAYER}/query",
        params={"where": "1=1", "outFields": ",".join(SOURCE_FIELDS), "returnGeometry": "false", "f": "json"},
        timeout=(4, 8),
    )
    response.raise_for_status()
    payload = response.json()
    if not isinstance(payload, dict) or payload.get("error") or payload.get("exceededTransferLimit"):
        raise ValueError("The canopy service returned an error or incomplete dataset.")
    features = payload.get("features")
    if not isinstance(features, list) or any(
        not isinstance(item, dict) or not isinstance(item.get("attributes"), dict) for item in features
    ):
        raise ValueError("The canopy service returned an unexpected response.")
    return prepare_canopy(pd.DataFrame(item["attributes"] for item in features))


def load_canopy(path: Path = CANOPY_SNAPSHOT) -> pd.DataFrame:
    try:
        raw = pd.read_csv(path)
    except FileNotFoundError:
        return fetch_canopy()
    return prepare_canopy(raw)


def join_canopy(hvi: pd.DataFrame, canopy: pd.DataFrame, boundaries: dict) -> pd.DataFrame:
    """Keep every HVI row and pair values only for keys in the verified boundary layer."""
    boundary_codes = {feature["properties"]["NTA2020"] for feature in boundaries["features"]}
    available = canopy.loc[canopy.NTA_ID.isin(boundary_codes), ["NTA_ID", "CanCov"]]
    return hvi.merge(
        available.rename(columns={"NTA_ID": "nta_code", "CanCov": "canopy_pct"}),
        on="nta_code", how="left", validate="one_to_one",
    )


if __name__ == "__main__":
    data = fetch_canopy()
    with TemporaryDirectory(dir=CANOPY_SNAPSHOT.parent, prefix=".canopy-") as scratch:
        temporary = Path(scratch) / CANOPY_SNAPSHOT.name
        data.to_csv(temporary, index=False)
        temporary.replace(CANOPY_SNAPSHOT)
    print(f"Saved {len(data)} validated NYC Parks records to {CANOPY_SNAPSHOT.name}.")
