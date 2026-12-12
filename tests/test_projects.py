from dataclasses import replace
import json

import pytest

from planner import TEMPLATES, new_draft
from projects import export_project, import_project, merge_project_activities
from test_activities import CODES, TODAY, new_activity

PROJECT = "a" * 32
OTHER = "b" * 32


def load(data):
    return import_project(data, CODES, TEMPLATES, TODAY)


def test_project_round_trip_keeps_unfinished_edits_and_only_its_linked_activities():
    draft = {**new_draft(), "title": "Renamed", "category": None, "objective": "", "activities": "  One\nTwo "}
    linked = replace(new_activity(), project_id=PROJECT)
    wrong_project = replace(new_activity(), project_id=OTHER)
    assert load(export_project(PROJECT, draft, [linked, wrong_project, new_activity()])) == (PROJECT, draft, [linked])


@pytest.mark.parametrize("change", [{"area": "unknown"}, {"category": []}, {"title": 2}, {"objective": "x" * 1201}])
def test_invalid_draft_is_rejected(change):
    with pytest.raises(ValueError):
        load(export_project(PROJECT, {**new_draft(), **change}, []))


def test_wrong_project_or_duplicate_activity_is_rejected():
    row = replace(new_activity(), project_id=PROJECT)
    payload = json.loads(export_project(PROJECT, new_draft(), [row, row]))
    with pytest.raises(ValueError, match="repeated"):
        load(json.dumps(payload).encode())
    payload["activities"].pop()
    payload["activities"][0]["project_id"] = OTHER
    with pytest.raises(ValueError, match="another project"):
        load(json.dumps(payload).encode())


def test_reopening_preserves_current_edits_and_unrelated_activity():
    saved = replace(new_activity(), project_id=PROJECT)
    edited = replace(saved, participants=9)
    unrelated = new_activity()
    new = replace(new_activity(), project_id=PROJECT)
    assert merge_project_activities([unrelated, edited], [saved, new]) == [unrelated, edited, new]
    with pytest.raises(ValueError, match="same ID"):
        merge_project_activities([replace(saved, project_id=OTHER)], [saved])
