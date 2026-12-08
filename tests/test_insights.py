import pandas as pd

from insights import canopy_benchmark


def test_benchmark_uses_available_neighborhoods_and_includes_zero():
    assert canopy_benchmark(pd.DataFrame({"canopy_pct": [0, 12, 80, None]})) == (12, 3)


def test_benchmark_is_unavailable_when_no_neighborhood_has_canopy():
    assert canopy_benchmark(pd.DataFrame({"canopy_pct": [None]})) == (None, 0)
