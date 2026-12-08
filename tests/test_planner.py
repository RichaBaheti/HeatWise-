from pathlib import Path
from unittest.mock import patch

from requests import Timeout
import streamlit as st
from streamlit.testing.v1 import AppTest

from planner import FIELDS, TEMPLATES, draft_errors, new_draft, select_template


def test_each_template_has_editable_defaults_and_new_drafts_are_independent():
    draft = new_draft()
    for category in TEMPLATES:
        applied = select_template({**draft, "area": "BX0101"}, category)
        assert applied["area"] == "BX0101"
        assert applied["category"] == category
        assert all(applied[field] for field in FIELDS)
    draft["title"] = "edited"
    assert new_draft()["title"] != "edited"


def test_required_fields_are_checked():
    assert len(draft_errors({**new_draft(), "title": " ", "objective": ""}, {"BX0101"})) == 3
    assert draft_errors({**new_draft(), "area": "BX0101"}, {"BX0101"}) == []


def test_planner_keeps_edits_and_missing_hvi_across_navigation():
    st.cache_data.clear()
    path = Path(__file__).resolve().parents[1] / "app.py"
    with patch("canopy.load_canopy", side_effect=Timeout):
        app = AppTest.from_file(path, default_timeout=20).run()
        nav = app.radio(key="heatwise_view")
        nav.set_value("Project Planner").run()
        app.selectbox(key="_planner_area").set_value("QN0171").run()
        app.text_input(key="_planner_title").set_value("My custom plan").run()
        app.selectbox(key="_planner_category").set_value(None).run()
        assert any("Choose a project category" in note.value for note in app.info)
        assert app.text_input(key="_planner_title").value == "My custom plan"
        assert not app.exception
        app.selectbox(key="_planner_category").set_value("Extreme-heat awareness").run()
        assert app.text_input(key="_planner_title").value == "My custom plan"
        app.radio(key="heatwise_view").set_value("Research methods").run()
        app.radio(key="heatwise_view").set_value("Project Planner").run()
        assert app.text_input(key="_planner_title").value == "My custom plan"
        assert app.selectbox(key="_planner_area").value == "QN0171"
        assert any("2023 HVI: Unavailable" in item.value for item in app.markdown)
        app.checkbox(key="_planner_confirm_reset").check().run()
        next(button for button in app.button if button.label == "Reset draft").click().run()
        assert app.selectbox(key="_planner_area").value is None
        assert app.text_input(key="_planner_title").value == new_draft()["title"]
        assert not app.exception


def test_each_template_has_official_guidance_and_proposed_metrics():
    from planning_guidance import GUIDANCE

    assert set(GUIDANCE) == set(TEMPLATES)
    for category, guide in GUIDANCE.items():
        assert guide.purpose and guide.context and guide.prerequisites and guide.challenge
        assert all(label and link.startswith("https://") for label, link in guide.resources)
        assert "Number of" in TEMPLATES[category][-1]
    assert "current hours" in GUIDANCE["Extreme-heat awareness"].prerequisites
    assert "utilities" in GUIDANCE["Tree stewardship and feasibility"].prerequisites
