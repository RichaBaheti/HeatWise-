"""Generate a printable draft proposal in memory using the report styles."""
from datetime import date
from io import BytesIO
from xml.sax.saxutils import escape

import pandas as pd
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph, SimpleDocTemplate

from canopy import CANOPY_LAYER, CANOPY_YEAR
from data_utils import BOUNDARY_DATASET_PAGE, DATASET_PAGE, HVI_YEAR
from planning_guidance import Guidance
from reports import GREEN, INK

DRAFT_NOTICE = "Draft Community Project Proposal — Not an Approved or Completed Project"


def make_proposal(draft: dict, area: pd.Series, guidance: Guidance, generated: date) -> bytes:
    buffer = BytesIO()
    document = SimpleDocTemplate(
        buffer, pagesize=letter, leftMargin=46, rightMargin=46, topMargin=49, bottomMargin=47,
        title=draft["title"].strip(), author="HeatWise", invariant=1,
    )
    body = ParagraphStyle("body", textColor=INK, fontSize=10.5, leading=15, spaceAfter=8)
    heading = ParagraphStyle(
        "heading", parent=body, fontName="Helvetica-Bold", textColor=GREEN, fontSize=13,
        leading=17, spaceBefore=9, spaceAfter=4, keepWithNext=True,
    )
    brand = ParagraphStyle("brand", parent=heading, fontSize=12, leading=15, spaceBefore=0)
    title = ParagraphStyle("title", parent=body, fontName="Helvetica-Bold", fontSize=24, leading=28)
    story = []

    def add(text, style=body):
        story.append(Paragraph(text, style))

    def user_text(field):
        # Interpret whitespace as paragraphs and keep user text out of ReportLab markup.
        return "<br/>".join(escape(line.strip()) for line in draft[field].splitlines() if line.strip()) or "To be decided."

    add("HEATWISE", brand)
    add(DRAFT_NOTICE, heading)
    add(user_text("title"), title)
    add(f"{escape(str(area.neighborhood))} · {escape(str(area.borough))} · 2020 NTA "
        f"{escape(str(area.nta_code))}<br/>Generated {generated.isoformat()} · {escape(draft['category'])}")

    add("Historical neighborhood observations", heading)
    hvi = "Unavailable" if pd.isna(area.hvi) else f"{int(area.hvi)} of 5"
    canopy = "Unavailable" if pd.isna(area.canopy_pct) else f"{area.canopy_pct:.2f}%"
    add(f"<b>{HVI_YEAR} Heat Vulnerability Index</b> &nbsp; {hvi}<br/>"
        f"<b>{CANOPY_YEAR} tree canopy coverage</b> &nbsp; {canopy}<br/>"
        "HVI is a relative category. Canopy is the share of land under tree crowns. Both describe historical conditions.")

    add("Proposed goal and audience", heading)
    add(user_text("objective"))
    add(f"<b>Intended audience</b><br/>{user_text('audience')}")
    for field, label in [
        ("activities", "Planned activities"), ("timeline", "Proposed timeline"), ("partners", "Potential partners"),
    ]:
        add(label, heading)
        add(user_text(field))
    add("Partner participation is unconfirmed.")
    add("Proposed measures of success", heading)
    add(user_text("metrics"))
    add("These are proposed activity measures. No results have been recorded.")

    add("Feasibility questions and next steps", heading)
    add(escape(guidance.prerequisites))
    add(escape(guidance.challenge))
    add("Discuss the draft with residents and check site conditions, partner interest, and applicable agency requirements. "
        "Historical area data cannot determine planting suitability or predict the effect of a proposed action.")

    add("Official sources", heading)
    for label, url in (
        (f"NYC Health Department {HVI_YEAR} HVI", DATASET_PAGE),
        (f"NYC Parks {CANOPY_YEAR} canopy, from 2017-2021 LiDAR analysis", CANOPY_LAYER),
        ("NYC City Planning 2020 Neighborhood Tabulation Areas", BOUNDARY_DATASET_PAGE),
        *guidance.resources,
    ):
        add(f'<link href="{escape(url)}" color="#17654e"><u>{escape(label)}</u></link><br/>{escape(url)}')

    def footer(canvas, doc):
        canvas.setFont("Helvetica", 9)
        canvas.setFillColor(GREEN)
        canvas.drawString(46, 30, "HeatWise | Draft proposal")
        canvas.drawRightString(566, 30, f"Page {doc.page}")

    document.build(story, onFirstPage=footer, onLaterPages=footer)
    return buffer.getvalue()
