from unittest.mock import Mock, patch

import pandas as pd
import pytest
from requests import Timeout

from canopy import SOURCE_FIELDS, fetch_canopy, join_canopy, load_canopy, prepare_canopy


def canopy_rows(*rows):
    return pd.DataFrame(rows, columns=SOURCE_FIELDS)


def test_percentages_handle_zero_missing_and_rounded_area():
    records = prepare_canopy(canopy_rows(
        ("bx0101 ", 0, 10, 0),
        ("BX0102", None, 10, None),
        ("BX0103", 16.34, 662.57, 108.25),
    ))
    assert records.NTA_ID.tolist() == ["BX0101", "BX0102", "BX0103"]
    assert records.CanCov.iloc[0] == 0
    assert pd.isna(records.CanCov.iloc[1])
    assert records.CanCov.iloc[2] == 16.34


@pytest.mark.parametrize("record", [
    ("BX01", 5, 100, 5),
    ("BX0101", -1, 100, 5),
    ("BX0101", 101, 100, 5),
    ("BX0101", "abc", 100, 5),
    ("BX0101", True, 100, 5),
    ("BX0101", 30, 100, 5),
    ("BX0101", 50, 100, 105),
    ("BX0101", 50, 0, 0),
    ("BX0101", 50, 100, float("inf")),
])
def test_invalid_pct_area_or_code(record):
    with pytest.raises(ValueError):
        prepare_canopy(canopy_rows(record))


def test_duplicate_codes_rejected_even_when_values_match():
    with pytest.raises(ValueError, match="duplicate"):
        prepare_canopy(canopy_rows(("BX0101", 5, 100, 5), ("bx0101 ", 5, 100, 5)))


def test_exact_join_excludes_different_geography_and_preserves_missing():
    hvi = pd.DataFrame({"nta_code": ["BX0101", "BX0102", "BX0103"], "hvi": [1, 2, 3]})
    canopy = prepare_canopy(canopy_rows(
        ("BX0101", 20, 100, 20), ("BX0103", 32, 100, 32), ("QN0101", 20, 100, 20),
    ))
    geo = {"features": [{"properties": {"NTA2020": code}} for code in ["BX0101", "BX0102"]]}
    result = join_canopy(hvi, canopy, geo)
    assert result.nta_code.tolist() == hvi.nta_code.tolist()
    assert result.canopy_pct.iloc[0] == 20
    assert result.canopy_pct.iloc[1:].isna().all()


def test_snapshot_is_preferred_and_can_be_loaded_offline(tmp_path):
    path = tmp_path / "canopy.csv"
    canopy_rows(("BX0101", 20, 100, 20)).to_csv(path, index=False)
    with patch("canopy.fetch_canopy") as fetch:
        assert load_canopy(path).CanCov.tolist() == [20]
        fetch.assert_not_called()


def test_no_local_snapshot_fetches_source_and_surfaces_timeout(tmp_path):
    with patch("canopy.requests.get", side_effect=Timeout):
        with pytest.raises(Timeout):
            load_canopy(tmp_path / "missing.csv")


@pytest.mark.parametrize("payload", [
    {"error": {"message": "Service unavailable"}},
    {"exceededTransferLimit": True, "features": []},
    {"features": [{"wrong": {}}]},
    {"features": []},
])
def test_malformed_or_incomplete_service_response(payload):
    response = Mock()
    response.json.return_value = payload
    with patch("canopy.requests.get", return_value=response):
        with pytest.raises(ValueError):
            fetch_canopy()


def test_service_response_retains_validated_source_columns():
    response = Mock()
    response.json.return_value = {
        "features": [{"attributes": dict(zip(SOURCE_FIELDS, ("BX0101", 20, 100, 20)))}]
    }
    with patch("canopy.requests.get", return_value=response):
        assert fetch_canopy().CanCov.tolist() == [20]
