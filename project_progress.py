"""Local one-page project progress reports."""
from dataclasses import dataclass
from datetime import date
from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph, SimpleDocTemplate, Table, TableStyle

from activities import COUNT_FIELDS
from impact import totals
from reports import GREEN, INK, PALE

PLAN_FIELDS = {"objective": "Objective", "activities": "Proposed activities", "metrics": "Proposed success measures"}
NOTES = (
    "Unknown means no count was reported. An explicit zero is shown as 0.",
    "Activities and counts are self-reported. Participant counts may include repeat attendance.",
    "Activity descriptions and individual records are omitted.",
)


@dataclass(frozen=True)
class Progress:
    title: str
    area: str
    generated: date
    plan: tuple[tuple[str, str], ...]
    activity_count: int
    period: str
    counts: tuple[tuple[str, str, str], ...]

    @property
    def activity_label(self):
        noun = "activity" if self.activity_count == 1 else "activities"
        return f"{self.activity_count} self-reported {noun}"


def plan_excerpt(text):
    cleaned = " ".join(text.split())
    if len(cleaned) > 170:
        return cleaned[:167].rstrip() + "..."
    return cleaned or "Not entered"


def summarize_project(draft, project_id, area, records, generated, include_plan=False):
    linked = [row for row in records if row.project_id == project_id]
    dates = sorted(row.occurred_on for row in linked)
    period = "No completed activities recorded" if not dates else dates[0]
    if dates and dates[0] != dates[-1]:
        period += f" to {dates[-1]}"
    measures = totals(linked)
    counts = []
    for field, label in COUNT_FIELDS.items():
        count, reported = measures[field]
        counts.append((label, "Unknown" if count is None else f"{count:,}", f"{reported} of {len(linked)}"))
    plan = tuple((label, plan_excerpt(draft[field])) for field, label in PLAN_FIELDS.items()) if include_plan else ()
    return Progress(draft["title"].strip(), area, generated, plan, len(linked), period, tuple(counts))


def make_progress_pdf(progress):
    output = BytesIO()
    doc = SimpleDocTemplate(output, pagesize=letter, leftMargin=45, rightMargin=45, topMargin=45,
                            bottomMargin=45, title="HeatWise project progress report", author="HeatWise", invariant=1)
    body = ParagraphStyle("progress_body", fontName="Helvetica", fontSize=10.5, leading=15,
                          textColor=INK, spaceAfter=5)
    heading = ParagraphStyle("progress_heading", parent=body, fontName="Helvetica-Bold", fontSize=13,
                             textColor=GREEN, spaceBefore=10, spaceAfter=5)
    title = ParagraphStyle("progress_title", parent=body, fontName="Helvetica-Bold", fontSize=20,
                           leading=23, spaceAfter=8)
    story = [
        Paragraph("HEATWISE / PROJECT PROGRESS REPORT", heading),
        Paragraph(escape(progress.title), title),
        Paragraph(escape(f"{progress.area} | Prepared {progress.generated.isoformat()}"), body),
        Paragraph("Project plan", heading),
    ]
    for label, value in progress.plan:
        story.append(Paragraph(f"<b>{label}</b><br/>{escape(value)}", body))
    if not progress.plan:
        story.append(Paragraph("Draft excerpts omitted for sharing.", body))
    story.extend([
        Paragraph("Completed activities", heading),
        Paragraph(f"<b>{progress.activity_label}</b> | {progress.period}", body),
    ])
    table = Table([("Measure", "Reported total", "Activities reporting"), *progress.counts],
                  colWidths=(240, 115, 155), hAlign="LEFT")
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), PALE),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("TEXTCOLOR", (0, 0), (-1, -1), INK),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
    ]))
    story.extend([table, Paragraph("Reading this report", heading)])
    story.extend(Paragraph(note, body) for note in NOTES)
    doc.build(story)
    return output.getvalue()
