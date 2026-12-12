from dataclasses import asdict
from datetime import date
import json

import pytest

from activities import (
    MAX_BYTES, MAX_RECORDS, PROVENANCE, SCHEMA, delete_activity, export_backup,
    from_form, import_backup, save_activity, validate_activity,
)

TODAY = date(2026, 12, 8)
CODES = {"QN0103", "QN0171"}


def new_activity(**overrides):
    return from_form({
        "kind": "Shade assessment", "area": "QN0103", "occurred_on": "2026-12-01",
        "description": "Walked a route.", "project": "Shade study",
        "participants": "0", "locations": "3", "materials": "", "other_label": "", "other_count": "",
        **overrides,
    }, CODES, TODAY, confirmed=True)


def test_create_edit_delete_and_backup_round_trip():
    original = new_activity()
    assert original.participants == 0 and original.materials is None
    assert original.provenance == PROVENANCE
    revised = validate_activity({**asdict(original), "description": "Updated notes"}, CODES, TODAY)
    entries = save_activity([], original)
    assert save_activity(entries, revised) == [revised]
    assert entries == [original]
    assert import_backup(export_backup(entries), CODES, TODAY) == entries
    assert delete_activity(entries, original.id) == []


def test_an_activity_requires_explicit_completion():
    with pytest.raises(ValueError, match="Confirm"):
        from_form({}, CODES, TODAY, confirmed=False)


@pytest.mark.parametrize("override", [
    {"participants": True}, {"locations": -1}, {"materials": 0.5}, {"area": "NY0001"},
    {"occurred_on": "2026-02-31"}, {"occurred_on": "2026-12-09"}, {"description": " "},
    {"provenance": "Independently verified"}, {"other_label": "Workshop kits"}, {"other_count": 2},
    {"project_id": "invalid"}, {"project": "\x00"}, {"description": "x" * 501},
])
def test_invalid_records_rejected(override):
    with pytest.raises(ValueError):
        validate_activity({**asdict(new_activity()), **override}, CODES, TODAY)


@pytest.mark.parametrize("payload", [
    b"x" * (MAX_BYTES + 1), b"\xff", b"{", b"[" * 2000,
    b'{"format":"heatwise-activities-v1","format":"heatwise-activities-v1","activities":[]}',
    b'{"format":"bad","activities":[]}',
])
def test_invalid_backup_rejected(payload):
    with pytest.raises(ValueError):
        import_backup(payload, CODES, TODAY)


def test_duplicate_records_and_oversized_lists_rejected():
    row = asdict(new_activity())
    for rows in [[row, row], [row] * (MAX_RECORDS + 1)]:
        with pytest.raises(ValueError):
            import_backup(json.dumps({"format": SCHEMA, "activities": rows}).encode(), CODES, TODAY)


def test_valid_extra_measure_and_canopy_only_area():
    record = new_activity(area="QN0171", other_label="Workshop kits", other_count="0")
    assert record.other_count == 0 and record.other_label == "Workshop kits"


def test_legacy_backup_preserves_title_only_association():
    record = new_activity()
    payload = json.loads(export_backup([record]))
    payload["format"] = "heatwise-activities-v1"
    del payload["activities"][0]["project_id"]
    assert import_backup(json.dumps(payload).encode(), CODES, TODAY) == [record]
