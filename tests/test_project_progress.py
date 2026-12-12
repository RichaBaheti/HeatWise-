from dataclasses import replace
from io import BytesIO

from pypdf import PdfReader

from planner import new_draft
from project_progress import make_progress_pdf, summarize_project
from test_activities import TODAY, new_activity

PROJECT = "a" * 32
AREA = "Astoria (Central) (QN0103)"


def test_report_preserves_zero_omits_private_text_and_excludes_same_title_unlinked_records():
    draft = {**new_draft(), "title": "Renamed project", "objective": "PRIVATE PLAN", "metrics": "Target 99"}
    activity = replace(new_activity(description="PRIVATE ACTIVITY"), project_id=PROJECT)
    report = summarize_project(draft, PROJECT, AREA, [activity, new_activity()], TODAY)
    assert report.activity_count == 1
    assert report.counts == (
        ("Reported participants", "0", "1 of 1"),
        ("Locations assessed", "3", "1 of 1"),
        ("Educational materials distributed", "Unknown", "0 of 1"),
    )
    page, = PdfReader(BytesIO(make_progress_pdf(report))).pages
    text = page.extract_text()
    for phrase in ("Renamed project", "1 self-reported activity", "Unknown", "2026-12-01"):
        assert phrase in text
    for omitted in ("PRIVATE ACTIVITY", "PRIVATE PLAN", "Target 99"):
        assert omitted not in text


def test_one_page_with_long_plan_and_no_completed_activities():
    draft = {**new_draft(), "title": "W" * 120, "objective": "<" * 1200,
             "metrics": "W" * 1200, "activities": "W" * 2400}
    report = summarize_project(draft, PROJECT, AREA, [], TODAY, include_plan=True)
    assert report.period == "No completed activities recorded"
    assert all(value == "Unknown" and coverage == "0 of 0" for _, value, coverage in report.counts)
    assert all(len(excerpt) == 170 and excerpt.endswith("...") for _, excerpt in report.plan)
    page, = PdfReader(BytesIO(make_progress_pdf(report))).pages
    assert "Proposed success measures" in page.extract_text()
