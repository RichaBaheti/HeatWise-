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


def test_search_no_results_and_reset():
    app = AppTest.from_file(APP_PATH, default_timeout=20).run()
    app.session_state["heatwise_filter_panel"] = True
    app.run()
    search = app.selectbox[0]
    bx_option = next(label for label in search.options if label.endswith("(BX0101)"))
    search.set_value(bx_option).run()
    assert [metric.value for metric in app.metric] == ["1", "5 / 5", "1"]
    app.multiselect[1].set_value(["Queens"]).run()
    assert "No neighborhoods match" in app.info[0].value
    app.selectbox[0].set_value(None)
    app.multiselect[1].set_value([]).run()
    assert app.metric[0].value == "197"
    assert not app.exception


def test_borough_and_hvi_filters_can_be_combined():
    app = AppTest.from_file(APP_PATH, default_timeout=20).run()
    app.session_state["heatwise_filter_panel"] = True
    app.run()
    app.multiselect[1].set_value(["Bronx"]).run()
    assert app.metric[0].value == "37"
    app.multiselect[0].set_value([5]).run()
    assert int(app.metric[0].value) == int(app.metric[2].value)
    assert app.metric[1].value == "5 / 5"
    app.multiselect[0].set_value([]).run()
    assert "No neighborhoods match" in app.info[0].value
    assert not app.exception


def test_official_dashboard_labels_hvi_and_surface_temperature_dates():
    app = AppTest.from_file(APP_PATH, default_timeout=20).run()
    captions = [caption.value for caption in app.caption]
    assert any("Historical 2023 HVI" in caption and "2020 NTA boundaries" in caption for caption in captions)
    assert any("land surface temperature" in caption and "August 27, 2020" in caption for caption in captions)


def test_official_navigation_keeps_community_available_after_no_heat_results():
    app = AppTest.from_file(APP_PATH, default_timeout=20).run()
    app.session_state["heatwise_filter_panel"] = True
    app.run()
    app.multiselect[0].set_value([]).run()
    assert "No neighborhoods match" in app.info[0].value
    app.radio(key="heatwise_view").set_value("Community Action").run()
    assert "Community Action" in [heading.value for heading in app.header]
    assert not app.exception


def test_profile_still_shows_hvi_after_canopy_request_times_out():
    from requests import Timeout

    st.cache_data.clear()
    with patch("canopy.load_canopy", side_effect=Timeout):
        app = AppTest.from_file(APP_PATH, default_timeout=20).run()
        app.radio(key="heatwise_view").set_value("Neighborhood profiles").run()
        app.selectbox[0].set_value("QN0103").run()
    assert [item.value for item in app.metric] == ["2 of 5", "Unavailable"]
    assert any("NYC Parks canopy data is unavailable" in item.value for item in app.info)
    assert not app.exception


def test_explorer_distinguishes_missing_canopy_from_empty_filters():
    import pandas as pd

    from canopy import SOURCE_FIELDS

    st.cache_data.clear()
    only_bronx = pd.DataFrame([("BX0101", 10, 100, 10)], columns=SOURCE_FIELDS)
    with patch("canopy.load_canopy", return_value=only_bronx):
        app = AppTest.from_file(APP_PATH, default_timeout=20).run()
        app.radio(key="heatwise_view").set_value("Canopy explorer").run()
        app.multiselect[0].set_value(["Queens"]).run()
        assert any("no verified canopy percentages" in item.value for item in app.info)
        app.multiselect[1].set_value([]).run()
    assert any("No neighborhoods match" in item.value for item in app.info)
    assert not app.exception


def test_canopy_explorer_handles_a_failed_request_without_affecting_dashboard():
    from requests import ConnectionError

    st.cache_data.clear()
    with patch("canopy.load_canopy", side_effect=ConnectionError):
        app = AppTest.from_file(APP_PATH, default_timeout=20).run()
        app.radio(key="heatwise_view").set_value("Canopy explorer").run()
        assert any("NYC Parks canopy data is unavailable" in item.value for item in app.info)
        app.radio(key="heatwise_view").set_value("Overview").run()
    assert app.metric[0].value == "197"
    assert not app.exception


def test_methods_explain_nonmatching_coverage_and_difference_units():
    app = AppTest.from_file(APP_PATH, default_timeout=20).run()
    app.radio(key="heatwise_view").set_value("Research methods").run()
    text = " ".join(item.value for item in app.markdown)
    assert "262 official areas" in text and "197 with published HVI" in text
    assert "percentage point" in text and not app.error
    assert not app.exception
