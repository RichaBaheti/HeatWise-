from datetime import date
from io import BytesIO

import pandas as pd
import pytest
from pypdf import PdfReader

from data_utils import load_boundaries, load_nyc_data
from reports import make_report, research_areas


def test_research_directory_keeps_areas_without_hvi_or_canopy():
    hvi = load_nyc_data()
    canopy = pd.DataFrame({"NTA_ID": ["QN0103", "QN0171"], "CanCov": [13.69, 20.0]})
    areas = research_areas(hvi, canopy, load_boundaries()).set_index("nta_code")
    assert len(areas) == 262
    assert areas.hvi.count() == 197
    assert areas.loc["QN0103", "canopy_pct"] == 13.69
    assert pd.isna(areas.loc["QN0171", "hvi"])
    assert areas.loc["QN0171", "canopy_pct"] == 20
    assert pd.isna(areas.loc["BX0101", "canopy_pct"])


def read_report(hvi, canopy, median=19.67, name="Astoria (Central)"):
    area = pd.Series({"neighborhood": name, "borough": "Queens", "nta_code": "QN0103", "hvi": hvi, "canopy_pct": canopy})
    reader = PdfReader(BytesIO(make_report(area, median, 197, date(2026, 12, 8))))
    assert len(reader.pages) == 1
    page = reader.pages[0]
    assert (page.mediabox.width, page.mediabox.height) == (612, 792)
    return page, page.extract_text()


def test_pdf_contains_source_values_date_and_links():
    page, text = read_report(2, 13.69)
    for expected in ["Astoria (Central)", "QN0103", "2 of 5", "13.69%", "19.67%", "-5.98 percentage points", "2026-12-08"]:
        assert expected in text
    urls = [item.get_object()["/A"]["/URI"] for item in page["/Annots"]]
    assert len(urls) == 5 and all(url.startswith("https://") for url in urls)


def test_pdf_handles_missing_hvi_and_preserves_zero_canopy():
    _, text = read_report(None, 0, name="Area with park & water")
    assert "Area with park & water" in text
    assert "Unavailable" in text and "0.00%" in text


def test_pdf_handles_missing_benchmark_and_both_measurements():
    _, text = read_report(None, None, median=None)
    assert text.count("Unavailable") == 2
    assert "paired measurements are missing" in text



def test_invalid_report_directory_schema_is_rejected(tmp_path):
    invalid = tmp_path / "directory.csv"
    invalid.write_text("other\nA\n")
    with pytest.raises(ValueError, match="missing required fields"):
        research_areas(load_nyc_data(), None, load_boundaries(), path=invalid)
