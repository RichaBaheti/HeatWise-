"""Exercise research workflows against a locally running HeatWise instance."""
import os
from pathlib import Path
import sys

from playwright.sync_api import expect, sync_playwright
from pypdf import PdfReader

BASE = os.getenv("HEATWISE_URL", "http://127.0.0.1:8766")
destination = Path(sys.argv[1])
destination.mkdir(parents=True, exist_ok=True)


def navigate(page, name):
    page.get_by_test_id("stRadio").filter(has_text="Explore HeatWise").get_by_text(name, exact=True).click()


def choose_area(page, label, code):
    picker = page.get_by_role("combobox", name=label)
    picker.click()
    picker.fill(code)
    page.get_by_role("option", name=code, exact=False).click()


def download_report(page, code):
    choose_area(page, "Report neighborhood", code)
    expect(page.get_by_role("heading", name=f"Report for {code}")).to_be_visible()
    label = page.get_by_role("button", name="Download research report (PDF)")
    with page.expect_download() as downloaded:
        label.click()
    assert downloaded.value.suggested_filename == f"heatwise-{code.lower()}-report.pdf"
    path = destination / downloaded.value.suggested_filename
    downloaded.value.save_as(path)
    reader = PdfReader(path)
    assert len(reader.pages) == 1
    assert reader.pages[0].mediabox.width == 612
    return reader.pages[0].extract_text()


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(channel="chrome")
    page = browser.new_page(viewport={"width": 1440, "height": 1050}, accept_downloads=True)
    page.set_default_timeout(12000)
    page.goto(BASE)
    expect(page.get_by_test_id("stMetricValue").first).to_have_text("197")
    navigate(page, "Reports")
    text = download_report(page, "QN0103")
    assert all(item in text for item in ["QN0103", "2 of 5", "13.69%", "19.67%"])
    text = download_report(page, "QN0171")
    assert "QN0171" in text and "Unavailable" in text and "Selected area" in text
    print("Downloaded and parsed two one-page reports, including an area without HVI.", flush=True)

    navigate(page, "Canopy explorer")
    expect(page.get_by_text("197 areas shown", exact=True)).to_be_visible()
    page.get_by_text("Show borough summaries", exact=True).click()
    expect(page.get_by_role("heading", name="Median tree canopy by borough and HVI category")).to_be_visible()
    expect(page.locator(".js-plotly-plot")).to_have_count(2)
    expect(page.get_by_test_id("stDataFrame").last).to_be_visible()
    page.get_by_role("heading", name="Median tree canopy by borough and HVI category").evaluate(
        "heading => document.querySelector('[data-testid=stMain]').scrollTop += heading.getBoundingClientRect().top - 72"
    )
    page.screenshot(path=destination / "heatwise-v03-borough-summary.png")

    navigate(page, "Overview")
    page.get_by_text("Filter neighborhoods", exact=True).click()
    search = page.get_by_role("combobox", name="Search neighborhood or NTA code")
    search.scroll_into_view_if_needed()
    search.fill("Astoria")
    search.press("Enter")
    expect(page.get_by_test_id("stMetricValue").first).to_have_text("4")
    page.get_by_role("tab", name="Compare").press("Enter")
    expect(page.get_by_text("Choose neighborhoods from the filtered results")).to_be_visible()
    widget = page.get_by_test_id("stMultiSelect").filter(has_text="Choose up to 8 neighborhoods").get_by_role("combobox")
    for count, name in enumerate(["Astoria (Central)", "Old Astoria-Hallets Point"], start=1):
        widget.click()
        page.get_by_role("option", name=name, exact=False).click()
        page.wait_for_function("count => document.querySelector('.js-plotly-plot')?.data?.[0]?.y?.length === count", arg=count)
    page.keyboard.press("Escape")
    expect(page.get_by_text("4.38 percentage points lower", exact=False)).to_be_visible()
    expect(page.get_by_text("HVI 2, lower than Old Astoria-Hallets Point", exact=False)).to_be_visible()
    print("Borough median chart, sample counts and comparison narratives passed.", flush=True)
    mobile = browser.new_page(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    mobile.goto(BASE)
    navigate(mobile, "Community Action")
    expect(mobile.get_by_role("heading", name="Community Action")).to_be_visible()
    choose_area(mobile, "Neighborhood for action context", "BX0101")
    expect(mobile.get_by_text("tree canopy below the NYC reference median", exact=False)).to_be_visible()
    choose_area(mobile, "Neighborhood for action context", "QN0171")
    expect(mobile.get_by_text("A measurement or reference is unavailable", exact=False)).to_be_visible()
    mobile.get_by_text("Share ways to find a cool place", exact=True).click()
    expect(mobile.get_by_role("link", name="NYC Cool Options finder")).to_be_visible()
    assert mobile.evaluate("document.documentElement.scrollWidth <= innerWidth")
    mobile.get_by_role("heading", name="Community Action").scroll_into_view_if_needed()
    mobile.screenshot(path=destination / "heatwise-v03-community-mobile.png")
    navigate(mobile, "Research methods")
    expect(mobile.get_by_role("heading", name="Why coverage varies")).to_be_visible()
    expect(mobile.get_by_text("197 with published HVI", exact=False)).to_be_visible()
    assert mobile.get_by_test_id("stRadio").filter(has_text="Explore HeatWise").evaluate(
        "nav => [...nav.querySelectorAll('label')].every(label => label.getBoundingClientRect().right <= innerWidth)"
    )
    print("Community action, missing HVI, research methods, and 390 px navigation passed.", flush=True)
    browser.close()
