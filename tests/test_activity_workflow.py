from pathlib import Path
from unittest.mock import patch

from requests import Timeout
import streamlit as st
from streamlit.testing.v1 import AppTest

from activity_views import RECORDS_KEY
from planner import PROJECT_ID_KEY

APP = Path(__file__).resolve().parents[1] / "app.py"


def button(app, label):
    return next(item for item in app.button if item.label == label)


def test_prefill_does_not_create_record_and_explicit_save_keeps_actual_counts():
    st.cache_data.clear()
    with patch("canopy.load_canopy", side_effect=Timeout):
        app = AppTest.from_file(APP, default_timeout=20).run()
        app.radio(key="heatwise_view").set_value("Project Planner").run()
        app.selectbox(key="_planner_area").set_value("QN0103").run()
        app.text_input(key="_planner_title").set_value("Neighborhood shade project").run()
        button(app, "Start activity from this draft").click().run()
        assert app.session_state[RECORDS_KEY] == []
        assert any(item.value == "Linked project — Neighborhood shade project" for item in app.text)
        assert next(field for field in app.selectbox if field.label == "Activity neighborhood").value == "QN0103"
        description = next(field for field in app.text_area if field.label == "What happened?")
        description.set_value("Walked three shade observation sites.")
        next(field for field in app.text_input if field.label == "Reported participants").set_value("0")
        button(app, "Save activity").click().run()
        assert "Confirm that this activity took place." in app.error[0].value
        assert app.session_state[RECORDS_KEY] == []
        next(field for field in app.checkbox if field.label == "I confirm this activity took place").check()
        button(app, "Save activity").click().run()
        row, = app.session_state[RECORDS_KEY]
        assert row.project == "Neighborhood shade project" and row.area == "QN0103"
        assert row.project_id == app.session_state[PROJECT_ID_KEY]
        assert row.participants == 0 and row.locations is None
        app.radio(key="heatwise_view").set_value("Community Impact").run()
        assert [m.value for m in app.metric] == ["1", "0", "Unknown", "Unknown"]
        assert not app.exception
