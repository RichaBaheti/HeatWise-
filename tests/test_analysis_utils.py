import pandas as pd

from analysis_utils import canopy_by_borough_and_hvi, comparison_notes


def test_comparison_uses_categories_and_percentage_points():
    data = pd.DataFrame({"neighborhood": ["A", "B"], "hvi": [4, 2], "canopy_pct": [20.5, 25.25]})
    notes = comparison_notes(data, 20.5)
    assert "higher than B (HVI 2)" in notes[0]
    assert "4.75 percentage points lower" in notes[1]
    assert "same canopy percentage at the displayed precision" in notes[2]


def test_equal_scores_and_missing_measurements():
    data = pd.DataFrame({"neighborhood": ["A", "B"], "hvi": [3, 3], "canopy_pct": [None, 0]})
    assert "same as" in comparison_notes(data, None)[0]
    assert comparison_notes(data, None)[1] == "A has no available tree canopy percentage."
    data.loc[0, "hvi"] = None
    assert "no published HVI" in comparison_notes(data, None)[0]


def test_borough_medians_count_missing_values_and_exclude_unscored_areas():
    data = pd.DataFrame({
        "borough": ["Queens"] * 5,
        "hvi": [4, 4, 4, 5, None],
        "canopy_pct": [0, 20, None, None, 100],
    })
    result = canopy_by_borough_and_hvi(data).set_index("hvi")
    assert list(result.index) == [4, 5]
    assert result.loc[4, "median_canopy"] == 10
    assert result.loc[4, ["areas", "with_canopy", "without_canopy"]].tolist() == [3, 2, 1]
    assert pd.isna(result.loc[5, "median_canopy"])
