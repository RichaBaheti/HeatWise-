import csv
from dataclasses import replace
from io import StringIO

from impact import breakdowns, filter_records, neighborhood_totals, project_key, summary_csv, totals
from test_activities import new_activity


def test_totals_distinguish_zero_from_unknown_and_report_coverage():
    rows = [new_activity(), new_activity(participants="", locations="2")]
    assert totals(rows) == {"participants": (0, 1), "locations": (5, 2), "materials": (None, 0)}
    assert totals([])["participants"] == (None, 0)


def test_filters_breakdown_and_group_totals():
    a = new_activity()
    b = replace(new_activity(), occurred_on="2026-11-15", area="QN0171", kind="Community meeting", project="Workshop")
    assert filter_records([a, b], [], []) == [a, b]
    assert filter_records([a, b], ["Community meeting"], ["QN0171"], "2026-11", (None, "Workshop")) == [b]
    assert filter_records([a, b], [], ["QN0103"], "2026-11") == []
    assert breakdowns([a, b])[1] == [("2026-11", 1), ("2026-12", 1)]
    assert neighborhood_totals([a, b])["QN0171"][0] == 1


def test_csv_preserves_zero_blank_and_provenance():
    labels = {"QN0103": "Astoria (Central)"}
    rows = list(csv.DictReader(StringIO(summary_csv([new_activity()], labels).decode())))
    assert rows[0]["participants"] == "0"
    assert rows[0]["materials"] == ""
    assert rows[0]["materials_records_reporting"] == "0"
    assert rows[0]["provenance"] == "Self-reported completed activity"


def test_project_filter_uses_stable_identity_instead_of_title():
    original = replace(new_activity(), project_id="a" * 32)
    renamed = replace(new_activity(), project="Renamed", project_id=original.project_id)
    another = replace(new_activity(), project_id="b" * 32)
    legacy = new_activity()
    rows = [original, renamed, another, legacy]
    assert filter_records(rows, [], [], project=project_key(renamed)) == [original, renamed]
    assert filter_records(rows, [], [], project=project_key(legacy)) == [legacy]
