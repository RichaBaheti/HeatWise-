"""Browser checks for the map and community planning workflow."""
import os
from pathlib import Path
import sys

from playwright.sync_api import expect, sync_playwright

BASE = os.getenv("HEATWISE_URL", "http://127.0.0.1:8766")
DEST = Path(sys.argv[1])
DEST.mkdir(parents=True, exist_ok=True)


def navigate(page, name):
    page.get_by_test_id("stRadio").filter(has_text="Explore HeatWise").get_by_text(name, exact=True).click()


def choose_area(page, name, code):
    selector = page.get_by_role("combobox", name=name)
    selector.click()
    selector.fill(code)
    page.get_by_role("option", name=code, exact=False).click()


def check_map(browser):
    phone = browser.new_page(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    phone.set_default_timeout(12000)
    phone.goto(BASE)
    expect(phone.get_by_test_id("stMetricValue").first).to_have_text("197")
    phone.get_by_role("tab", name="Map", exact=True).click()
    choose_area(phone, "Highlight a mapped neighborhood", "QN0103")
    expect(phone.get_by_text("Selected: Astoria (Central) (QN0103)", exact=False)).to_be_visible()
    expect(phone.get_by_text("2021 tree canopy: 13.69%", exact=False)).to_be_visible()
    expect(phone.locator("canvas.maplibregl-canvas")).to_be_visible()
    phone.wait_for_function("""() => {
        const data = document.querySelector('.js-plotly-plot')?.data;
        return data?.[0].locations.length === 197 && data[2]?.name === 'Selected neighborhood outline';
    }""")
    assert phone.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    phone.get_by_role("button", name="Open selected neighborhood profile").scroll_into_view_if_needed()
    phone.screenshot(path=DEST / "heatwise-v04-map-mobile.png")
    phone.get_by_role("button", name="Open selected neighborhood profile").click()
    expect(phone.get_by_role("heading", name="Astoria (Central)", exact=True)).to_be_visible()
    expect(phone.get_by_test_id("stMetricValue").nth(1)).to_have_text("13.69%")
    print("Mobile map selection, authentic outline, measurements and profile navigation passed.", flush=True)
    phone.close()


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(channel="chrome")
    check_map(browser)
    browser.close()
