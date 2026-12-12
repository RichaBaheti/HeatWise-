"""Validated, session-only activities and a versioned user-controlled backup."""
from dataclasses import asdict, dataclass, fields
from datetime import date
import json
import re
from uuid import uuid4

ACTIVITY_TYPES = ("Shade assessment", "Tree stewardship", "Heat-awareness outreach",
                  "Environmental education", "Community meeting", "Other activity")
MAX_BYTES = 1024 * 1024
MAX_RECORDS = 200
MAX_COUNT = 1_000_000
PROVENANCE = "Self-reported completed activity"
LEGACY_SCHEMA = "heatwise-activities-v1"
SCHEMA = "heatwise-activities-v2"
COUNT_FIELDS = {
    "participants": "Reported participants",
    "locations": "Locations assessed",
    "materials": "Educational materials distributed",
}


@dataclass(frozen=True)
class Activity:
    id: str
    kind: str
    area: str
    occurred_on: str
    description: str
    project: str
    participants: int | None
    locations: int | None
    materials: int | None
    other_label: str
    other_count: int | None
    provenance: str = PROVENANCE
    project_id: str | None = None


def valid_id(value):
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{32}", value) is not None


def checked_text(value, label, limit, required=False):
    if not isinstance(value, str) or len(value) > limit or re.search(r"[\x00-\x08\x0b-\x1f\x7f\ud800-\udfff]", value):
        raise ValueError(f"{label} must be plain text up to {limit} characters.")
    value = value.strip()
    if required and not value:
        raise ValueError(f"Enter {label.lower()}.")
    return value


def checked_count(value, label):
    if value is None:
        return None
    if type(value) is not int or not 0 <= value <= MAX_COUNT:
        raise ValueError(f"{label} must be a whole number from 0 to {MAX_COUNT:,}, or blank.")
    return value


def form_count(value, label):
    value = value.strip()
    if not value:
        return None
    if not re.fullmatch(r"[0-9]{1,7}", value):
        raise ValueError(f"{label} must be a whole number from 0 to {MAX_COUNT:,}, or blank.")
    return checked_count(int(value), label)


def validate_activity(raw, codes, today):
    if not isinstance(raw, dict) or raw.keys() != {field.name for field in fields(Activity)}:
        raise ValueError("The activity fields do not match this backup version.")
    if not valid_id(raw["id"]):
        raise ValueError("The activity has an invalid ID.")
    if raw["project_id"] is not None and not valid_id(raw["project_id"]):
        raise ValueError("The activity has an invalid project ID.")
    if raw["kind"] not in ACTIVITY_TYPES:
        raise ValueError("Choose a valid activity type.")
    if not isinstance(raw["area"], str) or raw["area"] not in codes:
        raise ValueError("Choose a neighborhood from the official list.")
    value = raw["occurred_on"]
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        raise ValueError("Enter a valid activity date.")
    try:
        occurred_on = date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError("Enter a valid activity date.") from exc
    if occurred_on > today:
        raise ValueError("An activity recorded as completed needs a date on or before today.")
    if raw["provenance"] != PROVENANCE:
        raise ValueError("Only self-reported completed activities can be restored.")

    cleaned = dict(raw)
    for key, label, limit, required in (
        ("description", "Activity description", 500, True),
        ("project", "Project title", 120, False),
        ("other_label", "Other measure name", 80, False),
    ):
        cleaned[key] = checked_text(raw[key], label, limit, required)
    for key, label in {**COUNT_FIELDS, "other_count": "Other measure count"}.items():
        cleaned[key] = checked_count(raw[key], label)
    if cleaned["project_id"] is not None and not cleaned["project"]:
        raise ValueError("An activity linked to a project needs a project title.")
    if bool(cleaned["other_label"]) != (cleaned["other_count"] is not None):
        raise ValueError("Provide both the other measure name and its count, or leave both blank.")
    return Activity(**cleaned)


def from_form(data, codes, today, *, confirmed, activity_id=None, project_id=None):
    if not confirmed:
        raise ValueError("Confirm that this activity took place.")
    return validate_activity({
        **data, "id": activity_id or uuid4().hex, "provenance": PROVENANCE, "project_id": project_id,
        **{key: form_count(data[key], label) for key, label in {**COUNT_FIELDS, "other_count": "Other measure count"}.items()},
    }, codes, today)


def save_activity(records, record):
    result = [record if entry.id == record.id else entry for entry in records]
    if not any(entry.id == record.id for entry in records):
        if len(records) >= MAX_RECORDS:
            raise ValueError(f"This session can hold {MAX_RECORDS} activities. Back up the list before deleting any records.")
        result.append(record)
    return result


def delete_activity(records, activity_id):
    return [entry for entry in records if entry.id != activity_id]


def export_backup(records):
    return json.dumps({"format": SCHEMA, "activities": [asdict(record) for record in records]},
                      ensure_ascii=False, indent=2).encode("utf-8")


def unique_keys(pairs):
    found = {}
    for key, value in pairs:
        if key in found:
            raise ValueError("The backup contains a repeated JSON field.")
        found[key] = value
    return found


def read_backup_json(data):
    if len(data) > MAX_BYTES:
        raise ValueError("Choose a JSON backup no larger than 1 MB.")
    try:
        return json.loads(data.decode("utf-8-sig"), object_pairs_hook=unique_keys)
    except (UnicodeError, ValueError, RecursionError) as exc:
        raise ValueError("The backup is not valid UTF-8 JSON.") from exc


def import_backup(data, codes, today):
    payload = read_backup_json(data)
    if (not isinstance(payload, dict) or payload.keys() != {"format", "activities"}
            or payload["format"] not in (SCHEMA, LEGACY_SCHEMA)):
        raise ValueError("Choose a HeatWise activity JSON backup with the supported version.")
    return backup_activities(payload["activities"], codes, today, legacy=payload["format"] == LEGACY_SCHEMA)


def backup_activities(rows, codes, today, *, legacy=False):
    if not isinstance(rows, list) or len(rows) > MAX_RECORDS:
        raise ValueError(f"A backup must contain a list of no more than {MAX_RECORDS} activities.")
    result = []
    seen = set()
    for index, raw in enumerate(rows, start=1):
        try:
            if legacy and isinstance(raw, dict):
                if "project_id" in raw:
                    raise ValueError("The activity fields do not match this backup version.")
                raw = {**raw, "project_id": None}
            record = validate_activity(raw, codes, today)
            if record.id in seen:
                raise ValueError("Activity ID is repeated.")
            seen.add(record.id)
        except ValueError as exc:
            raise ValueError(f"Activity {index}. {exc}") from exc
        result.append(record)
    return result
