import pandas as pd

from insights import canopy_benchmark


def test_benchmark_uses_available_neighborhoods_and_includes_zero():
    assert canopy_benchmark(pd.DataFrame({"canopy_pct": [0, 12, 80, None]})) == (12, 3)


def test_benchmark_is_unavailable_when_no_neighborhood_has_canopy():
    assert canopy_benchmark(pd.DataFrame({"canopy_pct": [None]})) == (None, 0)


def test_highlight_requires_both_high_score_and_strictly_below_median_canopy():
    from insights import high_hvi_low_canopy

    data = pd.DataFrame({"hvi": [3, 4, 5, 5, 4], "canopy_pct": [0, 14.99, 15, 16, None]})
    assert high_hvi_low_canopy(data, 15).tolist() == [False, True, False, False, False]
