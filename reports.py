"""Build local, letter-size research reports from verified NYC data."""
from datetime import date, datetime
from io import BytesIO
from pathlib import Path
from xml.sax.saxutils import escape
from zoneinfo import ZoneInfo

import pandas as pd
from reportlab.graphics.shapes import Drawing, Rect, String
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph, SimpleDocTemplate

from canopy import CANOPY_LAYER, CANOPY_YEAR, join_canopy
from data_utils import BOUNDARY_DATASET_PAGE, DATASET_PAGE, DATA_DIR, HVI_YEAR, NTA_CODE_PATTERN

INK = colors.HexColor("#152d24")
GREEN = colors.HexColor("#17654e")
SLATE = colors.HexColor("#53677f")
PALE = colors.HexColor("#e9f2ed")
COOL_OPTIONS = "https://finder.nyc.gov/coolingcenters/locations"
TREE_PLANTING = "https://portal.311.nyc.gov/article/?kanumber=KA-01895"


def research_areas(hvi: pd.DataFrame, canopy: pd.DataFrame | None, boundaries: dict,
                   path: Path = DATA_DIR / "nyc-nta-names.csv") -> pd.DataFrame:
    """Use the authoritative boundary roster, preserving areas without either measure."""
    roster = pd.read_csv(path, dtype="string").rename(
        columns={"NTA2020": "nta_code", "NTAName": "neighborhood", "BoroName": "borough"}
    )
    required = {"nta_code", "neighborhood", "borough"}
    if not required.issubset(roster.columns):
        raise ValueError("The official NTA directory is missing required fields.")
    ids = {item["properties"]["NTA2020"] for item in boundaries["features"]}
    if (
        not roster.nta_code.str.fullmatch(NTA_CODE_PATTERN, na=False).all()
        or roster.nta_code.duplicated().any()
        or set(roster.nta_code) != ids
        or not set(hvi.nta_code).issubset(ids)
        or roster[["neighborhood", "borough"]].isna().any().any()
    ):
        raise ValueError("The official NTA roster does not match the boundary data.")
    data = roster.merge(hvi[["nta_code", "hvi"]], on="nta_code", how="left", validate="one_to_one")
    if canopy is None:
        data["canopy_pct"] = float("nan")
        return data
    return join_canopy(data, canopy, boundaries)


def report_date() -> date:
    return datetime.now(ZoneInfo("America/New_York")).date()


def coverage_chart(coverage: float, median: float) -> Drawing:
    chart = Drawing(516, 107)
    start, length = 145, 295
    for value, label, color, y in (
        (coverage, "Selected area", GREEN, 69), (median, "NYC reference median", SLATE, 37)
    ):
        chart.add(String(0, y + 4, label, fontName="Helvetica", fontSize=10, fillColor=INK))
        chart.add(Rect(start, y, length, 13, fillColor=PALE, strokeColor=None))
        chart.add(Rect(start, y, length * value / 100, 13, fillColor=color, strokeColor=None))
        chart.add(String(453, y + 3, f"{value:.2f}%", fontName="Helvetica-Bold", fontSize=11, fillColor=INK))
    for fraction in (0, 0.5, 1):
        chart.add(String(start + length * fraction, 17, f"{fraction:.0%}", fontSize=9, textAnchor="middle", fillColor=INK))
    return chart


def make_report(area: pd.Series, median: float | None, count: int, generated: date) -> bytes:
    stream = BytesIO()
    name = str(area.neighborhood)
    doc = SimpleDocTemplate(
        stream, pagesize=letter, leftMargin=42, rightMargin=42, topMargin=47, bottomMargin=42,
        title=f"HeatWise neighborhood research report - {name}", author="HeatWise",
    )
    styles = {
        "brand": ParagraphStyle("brand", fontName="Helvetica-Bold", fontSize=13, leading=16, textColor=GREEN, spaceAfter=12),
        "title": ParagraphStyle("title", fontName="Helvetica-Bold", fontSize=27, leading=31, textColor=INK, spaceAfter=7),
        "heading": ParagraphStyle("heading", fontName="Helvetica-Bold", fontSize=14, leading=17, textColor=GREEN, spaceBefore=11, spaceAfter=5),
        "body": ParagraphStyle("body", fontSize=10.5, leading=15, textColor=INK, spaceAfter=7, alignment=TA_LEFT),
        "source": ParagraphStyle("source", fontSize=9, leading=12, textColor=INK, spaceAfter=5),
    }
    story = []

    def add(text, style="body"):
        story.append(Paragraph(text, styles[style]))

    def source(label, url):
        add(f'<link href="{escape(url)}" color="#17654e"><u>{label}</u></link><br/>{escape(url)}', "source")

    add("HEATWISE / NEIGHBORHOOD RESEARCH REPORT", "brand")
    add(escape(name), "title")
    add(f"{escape(str(area.borough))} | 2020 NTA {escape(str(area.nta_code))} | Generated {generated.isoformat()}")
    hvi = "Unavailable" if pd.isna(area.hvi) else f"{int(area.hvi)} of 5"
    canopy = "Unavailable" if pd.isna(area.canopy_pct) else f"{area.canopy_pct:.2f}%"
    add("Historical measurements", "heading")
    add(f"<b>NYC Heat Vulnerability Index ({HVI_YEAR})</b> &nbsp; {hvi}<br/>"
        f"<b>Tree canopy coverage ({CANOPY_YEAR})</b> &nbsp; {canopy}")
    add("HVI is a relative neighborhood category from 1 (lowest) to 5 (highest). "
        "Tree canopy is the share of land under tree crowns. Both describe historical conditions.")
    add("Tree canopy comparison", "heading")
    if pd.notna(area.canopy_pct) and median is not None:
        story.append(coverage_chart(float(area.canopy_pct), median))
        difference = float(area.canopy_pct) - median
        add(f"<b>{difference:+.2f} percentage points</b> relative to the unweighted median of {count} NYC areas with both measures.")
    else:
        if median is not None:
            add(f"The median was {median:.2f}% across {count} NYC areas with both measures. A comparison is unavailable for this area.")
        else:
            add("The NYC reference and comparison are unavailable because paired measurements are missing.")
    add("Ideas to investigate", "heading")
    add("Ask residents which walking routes and waiting areas lack shade. Consult NYC Parks about ownership, utilities, maintenance and planting rules. "
        "Check NYC Cool Options for current cooling locations. These data cannot determine planting feasibility or predict temperature changes.")
    add(f'<link href="{TREE_PLANTING}" color="#17654e"><u>NYC street tree planting guidance</u></link> &nbsp; | &nbsp; '
        f'<link href="{COOL_OPTIONS}" color="#17654e"><u>NYC Cool Options</u></link>', "source")
    add("Sources and coverage", "heading")
    source(f"NYC Health Department HVI ({HVI_YEAR} indicator; historical inputs)", DATASET_PAGE)
    source(f"NYC Parks, University of Vermont and The Nature Conservancy ({CANOPY_YEAR} canopy; 2017-2021 LiDAR analysis)", CANOPY_LAYER)
    source("NYC City Planning 2020 Neighborhood Tabulation Areas", BOUNDARY_DATASET_PAGE)
    add("Exact NTA codes connect the sources. The layers cover different areas and periods. A missing value gives no indication of the area's conditions.", "source")
    doc.build(story)
    return stream.getvalue()
