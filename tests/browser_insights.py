"""Check the official v0.2 views on a localhost app with a downloaded canopy snapshot."""
import os
from pathlib import Path
import re
import sys

from playwright.sync_api import expect, sync_playwright

BASE = os.getenv("HEATWISE_URL", "http://127.0.0.1:8766")
destination = Path(sys.argv[1])
destination.mkdir(parents=True, exist_ok=True)


def navigate(page, view):
    nav = page.get_by_test_id("stRadio").filter(has_text="Explore HeatWise")
    nav.get_by_text(view, exact=True).click()


def picker(page, label):
    return page.get_by_test_id("stMultiSelect").filter(has_text=label)


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(channel="chrome")
    desktop = browser.new_page(viewport={"width": 1440, "height": 1060})
    desktop.set_default_timeout(10000)
    desktop.route(re.compile(r"^https?://(?!127\.0\.0\.1:)"), lambda route: route.abort())
    errors = []
    desktop.on("pageerror", lambda error: errors.append(str(error)))
    desktop.goto(BASE)
    expect(desktop.get_by_test_id("stMetricValue").first).to_have_text("197", timeout=20000)

    navigate(desktop, "Neighborhood profiles")
    expect(desktop.get_by_text("Choose a neighborhood to see its score", exact=False)).to_be_visible()
    selector = desktop.get_by_role("combobox", name="Choose a neighborhood")
    selector.click()
    selector.fill("QN0103")
    desktop.get_by_role("option", name="Astoria (Central) (QN0103)").click()
    expect(desktop.get_by_role("heading", name="Astoria (Central)")).to_be_visible()
    expect(desktop.get_by_test_id("stMetricValue").nth(0)).to_have_text("2 of 5")
    expect(desktop.get_by_test_id("stMetricValue").nth(1)).to_have_text("13.69%")
    expect(desktop.get_by_text("relative to the median of 197 NYC areas", exact=False)).to_be_visible()
    expect(desktop.get_by_text("Satellite land surface temperature, August 27, 2020:", exact=False)).to_be_visible()
    desktop.set_viewport_size({"width": 1440, "height": 1490})
    desktop.screenshot(path=destination / "heatwise-v02-profile.png")
    desktop.set_viewport_size({"width": 1440, "height": 1060})
    print("Profile selector, scores, fixed benchmark and observation date passed.", flush=True)

    navigate(desktop, "Canopy explorer")
    expect(desktop.get_by_text("197 areas shown", exact=True)).to_be_visible()
    desktop.get_by_text("Highlight high HVI and lower canopy", exact=True).click()
    expect(desktop.get_by_text("197 areas shown · 48 highlighted")).to_be_visible()
    plot = desktop.locator(".js-plotly-plot")
    desktop.wait_for_function("document.querySelector('.js-plotly-plot')?.data?.length === 2")
    traces = plot.evaluate("plot => plot.data.map(trace => ({name: trace.name, points: trace.customdata.length, hover: trace.hovertemplate}))")
    assert sum(trace["points"] for trace in traces) == 197
    assert next(trace for trace in traces if trace["name"] == "Highlighted")["points"] == 48
    assert "customdata[0]" in traces[0]["hover"] and "Canopy:" in traces[0]["hover"] and "HVI" in traces[0]["hover"]
    point = desktop.locator(".scatterlayer .point").last
    point.scroll_into_view_if_needed()
    box = point.bounding_box()
    assert box is not None
    desktop.mouse.move(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
    expect(desktop.locator(".hoverlayer").get_by_text("Canopy:", exact=False)).to_be_visible()
    desktop.get_by_text("View canopy and HVI values as a table").click()
    expect(desktop.get_by_test_id("stDataFrame")).to_be_visible()
    desktop.get_by_text("View canopy and HVI values as a table").click()
    desktop.get_by_role("heading", name="Canopy and vulnerability explorer").scroll_into_view_if_needed()
    desktop.screenshot(path=destination / "heatwise-v02-canopy.png")

    picker(desktop, "Canopy explorer boroughs").get_by_role("combobox").click()
    desktop.get_by_role("option", name="Queens", exact=True).click()
    desktop.keyboard.press("Escape")
    expect(desktop.get_by_text("59 areas shown", exact=False)).to_be_visible()
    levels = picker(desktop, "Canopy explorer HVI levels")
    levels.get_by_role("button", name="Clear all").click()
    expect(desktop.get_by_text("No neighborhoods match these filters", exact=False)).to_be_visible()
    levels.get_by_role("combobox").click()
    desktop.get_by_role("option", name="5", exact=True).click()
    desktop.keyboard.press("Escape")
    expect(desktop.get_by_text("7 areas shown · 5 highlighted")).to_be_visible()
    expect(desktop.get_by_text("19.67%", exact=False)).to_be_visible()
    print("Scatterplot, hover, table, highlighting, filters and empty recovery passed.", flush=True)

    navigate(desktop, "Community Action")
    expect(desktop.get_by_role("heading", name="Understand the neighborhood scores")).to_be_visible()
    desktop.get_by_text("Share ways to find a cool place", exact=True).click()
    expect(desktop.get_by_role("link", name="NYC Cool Options finder")).to_have_attribute("href", "https://finder.nyc.gov/coolingcenters/locations")
    navigate(desktop, "Overview")
    expect(desktop.get_by_role("tab", name="Compare")).to_be_visible()
    assert not errors, errors

    mobile = browser.new_page(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    mobile.goto(BASE)
    expect(mobile.get_by_test_id("stMetricValue").first).to_have_text("197")
    for view, heading in [
        ("Neighborhood profiles", "Neighborhood profile"),
        ("Canopy explorer", "Canopy and vulnerability explorer"),
        ("Community Action", "Community Action"),
    ]:
        navigate(mobile, view)
        expect(mobile.get_by_role("heading", name=heading, exact=True)).to_be_visible()
        assert mobile.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
        assert mobile.get_by_test_id("stRadio").filter(has_text="Explore HeatWise").evaluate(
            "nav => [...nav.querySelectorAll('label')].every(label => label.getBoundingClientRect().right <= innerWidth)"
        )
        if view == "Neighborhood profiles":
            mobile_selector = mobile.get_by_role("combobox", name="Choose a neighborhood")
            mobile_selector.click()
            mobile_selector.fill("BX0802")
            mobile.get_by_role("option", name="Kingsbridge-Marble Hill (BX0802)").click()
            expect(mobile.get_by_test_id("stMetricValue").nth(1)).to_have_text("20.14%")
        elif view == "Canopy explorer":
            expect(mobile.locator(".js-plotly-plot")).to_be_visible()
            mobile.screenshot(path=destination / "heatwise-v02-mobile.png", full_page=True)
    print("Community resources and narrow-width navigation passed.", flush=True)
    browser.close()
