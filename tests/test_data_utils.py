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
