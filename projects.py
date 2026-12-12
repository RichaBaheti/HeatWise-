"""Portable local project drafts and their explicitly linked activity records."""
from dataclasses import asdict
import json

from activities import MAX_RECORDS, backup_activities, checked_text, read_backup_json, valid_id

PROJECT_SCHEMA = "heatwise-project-v1"
FIELDS = {
    "title": ("Project title", 120),
    "objective": ("Project objective", 1200),
    "audience": ("Intended audience", 600),
    "activities": ("Proposed activities", 2400),
    "partners": ("Potential partners", 900),
    "timeline": ("Proposed timeline", 1200),
    "metrics": ("Proposed success measures", 1200),
}


def export_project(project_id, draft, records):
    return json.dumps({
        "format": PROJECT_SCHEMA,
        "project_id": project_id,
        "draft": draft,
        "activities": [asdict(row) for row in records if row.project_id == project_id],
    }, ensure_ascii=False, indent=2).encode("utf-8")


def validate_draft(draft, codes, categories):
    if not isinstance(draft, dict) or draft.keys() != {"area", "category", *FIELDS}:
        raise ValueError("The draft fields do not match this project file version.")
    for field, options in (("area", codes), ("category", categories)):
        value = draft[field]
        if value is not None and (not isinstance(value, str) or value not in options):
            raise ValueError(f"Choose a valid project {field}.")
    for field, (label, limit) in FIELDS.items():
        checked_text(draft[field], label, limit)


def import_project(data, codes, categories, today):
    payload = read_backup_json(data)
    if (not isinstance(payload, dict) or payload.keys() != {"format", "project_id", "draft", "activities"}
            or payload["format"] != PROJECT_SCHEMA):
        raise ValueError("Choose a HeatWise editable project JSON file.")
    project_id, draft = payload["project_id"], payload["draft"]
    if not valid_id(project_id):
        raise ValueError("The project has an invalid ID.")
    validate_draft(draft, codes, categories)
    activities = backup_activities(payload["activities"], codes, today)
    if any(row.project_id != project_id for row in activities):
        raise ValueError("The project file contains an activity linked to another project.")
    return project_id, draft, activities


def merge_project_activities(records, imported):
    existing = {row.id: row for row in records}
    for row in imported:
        if row.id in existing and existing[row.id].project_id != row.project_id:
            raise ValueError("An activity in this file has the same ID as an activity in another project.")
    added = [row for row in imported if row.id not in existing]
    if len(records) + len(added) > MAX_RECORDS:
        raise ValueError(f"Opening this project would exceed the session limit of {MAX_RECORDS} activities.")
    return [*records, *added]
