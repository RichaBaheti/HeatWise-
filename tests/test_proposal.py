from datetime import date
from io import BytesIO

import pandas as pd
from pypdf import PdfReader

from planner import FIELDS, draft_errors, new_draft
from planning_guidance import GUIDANCE
from proposal import DRAFT_NOTICE, make_proposal

AREA = pd.Series({"neighborhood": "Astoria (Central)", "nta_code": "QN0103", "borough": "Queens", "hvi": 2, "canopy_pct": 13.69})


def read(draft, area=AREA):
    pdf = PdfReader(BytesIO(make_proposal(draft, area, GUIDANCE[draft["category"]], date(2026, 12, 8))))
    return pdf, "\n".join(page.extract_text() for page in pdf.pages)


def test_proposal_shows_status_verified_values_dates_and_unconfirmed_partners():
    draft = {**new_draft(), "title": "Shade & walk <pilot>", "partners": ""}
    _, text = read(draft)
    assert DRAFT_NOTICE in text
    for value in ("Shade & walk <pilot>", "QN0103", "2 of 5", "13.69%", "2026-12-08",
                  "To be decided.", "Partner participation is unconfirmed.", "No results have been recorded."):
        assert value in text


def test_long_draft_paginates_and_retains_end_of_fields_for_missing_data():
    draft = new_draft()
    for field in ("activities", "timeline", "metrics"):
        limit = FIELDS[field][1]
        draft[field] = ("Review assumptions with residents. " * 100)[:limit - 32] + f" END-{field.upper()}"
    area = AREA.copy()
    area[["hvi", "canopy_pct"]] = None
    pdf, text = read(draft, area)
    assert len(pdf.pages) >= 3
    assert text.count("Unavailable") == 2
    assert all(f"END-{field}" in text for field in ("ACTIVITIES", "TIMELINE", "METRICS"))
    for number, page in enumerate(pdf.pages, 1):
        assert page.mediabox.width == 612 and page.mediabox.height == 792
        assert f"Page {number}" in page.extract_text()


def test_draft_validation_rejects_oversized_text():
    draft = {**new_draft(), "area": "QN0103", "activities": "x" * 2401}
    assert draft_errors(draft, {"QN0103"}) == ["Proposed activities must be 2400 characters or fewer."]



def test_same_draft_and_observations_generate_stable_media_across_reruns():
    draft = new_draft()
    generation_date = date(2026, 12, 8)
    guide = GUIDANCE[draft["category"]]
    assert make_proposal(draft, AREA, guide, generation_date) == make_proposal(draft, AREA, guide, generation_date)
