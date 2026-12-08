import pandas as pd
import pytest
from data_utils import prepare_hvi, demo_data, normalize

def test_normalize():
    assert normalize('Heat Vulnerability Index (HVI)') == 'heat_vulnerability_index_hvi'

def test_prepare_hvi():
    raw = pd.DataFrame({'NTA Name':['Alpha', 'Beta', 'Bad'], 'HVI':[5, '2', 8], 'Percent Vegetative Cover':[12, 32, 11]})
    out = prepare_hvi(raw)
    assert list(out.neighborhood) == ['Alpha', 'Beta']
    assert list(out.hvi) == [5, 2]
    assert 'vegetation_pct' in out

def test_missing_hvi():
    with pytest.raises(ValueError, match='HVI'):
        prepare_hvi(pd.DataFrame({'neighborhood':['Alpha']}))

def test_demo_data_is_valid():
    data = prepare_hvi(demo_data())
    assert len(data) == 6
    assert data.hvi.between(1,5).all()


def test_upload_rejects_fractional_scores_and_missing_names():
    data = pd.DataFrame({"neighborhood": ["Valid", "Fraction", None, "  "], "hvi": [2, 4.5, 4, 5]})
    assert prepare_hvi(data).neighborhood.tolist() == ["Valid"]


def test_official_snapshot_and_boundary_join():
    from data_utils import load_boundaries, load_nyc_data

    nyc = load_nyc_data()
    ids = {feature["properties"]["NTA2020"] for feature in load_boundaries()["features"]}
    assert len(nyc) == nyc.nta_code.nunique() == 197
    assert nyc.nta_code.eq("BX0802").sum() == 1
    assert len(ids) == 262
    assert set(nyc.nta_code) <= ids
    assert nyc.hvi.value_counts().sort_index().tolist() == [37, 40, 40, 40, 40]
    assert nyc.set_index("nta_code").loc["BX0101", "neighborhood"] == "Mott Haven-Port Morris"


@pytest.mark.parametrize("rows", [
    "XX0101,Example,4,20,91\n",
    "BX0101,Example,4.5,20,91\n",
    "BX0101,,4,20,91\n",
    "BX0101,Example,4,20,91\nBX0101,Other,5,20,91\n",
])
def test_invalid_official_records(tmp_path, rows):
    from data_utils import load_nyc_data

    path = tmp_path / "invalid.csv"
    path.write_text("NTACode,GEONAME,HVI_RANK,GREENSPACE,SURFACE_TEMP\n" + rows)
    with pytest.raises(ValueError, match="invalid or duplicate"):
        load_nyc_data(path)


def test_unavailable_or_malformed_data(tmp_path):
    from data_utils import load_boundaries, load_nyc_data

    with pytest.raises(FileNotFoundError):
        load_nyc_data(tmp_path / "absent.csv")
    path = tmp_path / "invalid.geojson"
    path.write_text('{"type": "FeatureCollection", "features": []}')
    with pytest.raises(ValueError, match="no features"):
        load_boundaries(path)


def test_filter_and_compare_use_stable_nta_codes():
    from data_utils import compare_neighborhoods, filter_neighborhoods, load_nyc_data

    data = load_nyc_data()
    assert filter_neighborhoods(data, [5], " bx0101 ", ["Bronx"]).nta_code.tolist() == ["BX0101"]
    assert filter_neighborhoods(data, [5], "BX0101", ["Queens"]).empty
    assert filter_neighborhoods(data, [1, 2, 3, 4, 5], "[").empty
    assert compare_neighborhoods(data, ["BX0101"]).hvi.tolist() == [5]


def test_boolean_csv_values_are_not_hvi_scores():
    with pytest.raises(ValueError, match="No valid HVI scores"):
        prepare_hvi(pd.DataFrame({"neighborhood": ["A", "B"], "hvi": [True, False]}))


def test_documented_vegetation_header_is_available_for_uploaded_comparison():
    raw = pd.DataFrame({"neighborhood": ["A", "B"], "hvi": [5, 4], "vegetation_pct": [30, 250]})
    prepared = prepare_hvi(raw)
    assert prepared.vegetation_pct.iloc[0] == 30
    assert pd.isna(prepared.vegetation_pct.iloc[1])


def test_map_outline_uses_real_multipart_coordinates_without_connecting_parts():
    from data_utils import load_boundaries, neighborhood_outline

    collection = load_boundaries()
    feature = next(item for item in collection["features"] if item["geometry"]["type"] == "MultiPolygon")
    longitudes, latitudes = neighborhood_outline(feature)
    count = len(feature["geometry"]["coordinates"])
    first = feature["geometry"]["coordinates"][0][0][0]
    assert (longitudes[0], latitudes[0]) == tuple(first[:2])
    assert longitudes.count(None) == latitudes.count(None) == count
