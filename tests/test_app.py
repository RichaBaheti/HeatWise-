from pathlib import Path
from unittest.mock import patch

import streamlit as st
from streamlit.testing.v1 import AppTest

APP_PATH = Path(__file__).resolve().parents[1] / "app.py"


def test_official_dashboard_loads_bundled_data():
    app = AppTest.from_file(APP_PATH, default_timeout=20).run()
    assert app.metric[0].value == "197"
    assert not app.exception


def test_missing_snapshot_allows_switching_to_demo():
    st.cache_data.clear()
    with patch("data_utils.load_nyc_data", side_effect=FileNotFoundError):
        app = AppTest.from_file(APP_PATH, default_timeout=20).run()
        assert "could not be read" in app.error[0].value
        app.radio[0].set_value("Fictional demo").run()
    assert app.metric[0].value == "6"
    assert not app.exception
