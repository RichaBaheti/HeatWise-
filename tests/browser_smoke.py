import csv
import os
import re
from pathlib import Path
import sys

from playwright.sync_api import expect, sync_playwright

BASE = os.getenv("HEATWISE_URL", "http://127.0.0.1:8766")
DEST = Path(sys.argv[1]).resolve()
DEST.mkdir(parents=True, exist_ok=True)


def search(page, query):
    field = page.get_by_role("combobox", name="Search neighborhood or NTA code")
    try:
        if not field.is_visible():
            page.get_by_text("Filter neighborhoods", exact=True).click()
        field.scroll_into_view_if_needed()
        clear = page.get_by_test_id("stSelectbox").filter(has=field).get_by_role("button", name="Clear value")
        if clear.is_visible():
            clear.click()
            expect(field).to_have_value("")
        if query:
            field.fill(query)
            page.get_by_role("option", name=f"Add: {query}", exact=True).click()
    except Exception:
        print(page.locator("body").inner_text()[:4500], flush=True)
        raise


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(channel="chrome")
    page = browser.new_page(viewport={"width": 1440, "height": 1140}, accept_downloads=True)
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(BASE)
    expect(page.get_by_role("heading", name="HeatWise", exact=True)).to_be_visible()
    expect(page.get_by_test_id("stMetricValue").first).to_have_text("197")
    provenance = page.get_by_text("Historical 2023 HVI", exact=False)
    contrast = provenance.evaluate("""element => {
        const channel = value => {
            const s = value / 255;
            return s <= 0.04045 ? s / 12.92 : ((s + 0.055) / 1.055) ** 2.4;
        };
        let opacity = 1;
        for (let node = element; node; node = node.parentElement) {
            opacity *= Number(getComputedStyle(node).opacity);
        }
        const rgb = getComputedStyle(element).color.match(/\d+/g).map(Number)
            .map(value => value * opacity + 255 * (1 - opacity));
        const luminance = rgb.slice(0, 3).reduce(
            (sum, value, index) => sum + channel(value) * [0.2126, 0.7152, 0.0722][index], 0
        );
        return 1.05 / (0.05 + luminance);
    }""")
    assert contrast >= 4.5, f"Official provenance caption contrast on white: {contrast:.2f}"
    expect(page.get_by_text("HVI 1: 37, HVI 2: 40, HVI 3: 40, HVI 4: 40, HVI 5: 40")).to_be_visible()
    field = page.get_by_role("combobox", name="Search neighborhood or NTA code")
    expect(field).to_be_hidden()
    page.get_by_text("Filter neighborhoods", exact=True).click()
    field.scroll_into_view_if_needed()
    field.fill("astoria")
    expect(page.get_by_role("option", name="Astoria (Central) (QN0103)", exact=True)).to_be_visible()
    field.fill("Astoria (Central) (QN0103)")
    field.press("Enter")
    expect(page.get_by_test_id("stMetricValue").first).to_have_text("1")
    search(page, "astoria")
    expect(page.get_by_test_id("stMetricValue").first).to_have_text("4")
    page.get_by_role("button", name="Done", exact=True).click()
    expect(field).to_be_hidden()
    page.get_by_text("Research methods", exact=True).click()
    page.get_by_test_id("stRadio").filter(has_text="Explore HeatWise").get_by_text("Overview", exact=True).click()
    expect(page.get_by_test_id("stMetricValue").first).to_have_text("4")
    expect(field).to_be_hidden()
    with page.expect_download() as download_info:
        page.get_by_role("button", name="Download filtered CSV").click()
    download = download_info.value
    assert download.suggested_filename == "heatwise_filtered_results.csv"
    with download.path().open(encoding="utf-8") as exported:
        rows = list(csv.DictReader(exported))
    assert len(rows) == 4 and all("astoria" in row["neighborhood"].lower() for row in rows)
    assert {row["data_source"] for row in rows} == {"NYC official dataset"}
    assert {row["snapshot_downloaded"] for row in rows} == {"2026-12-08"}
    assert {row["hvi_year"] for row in rows} == {"2023"}
    assert {row["surface_temp_observed"] for row in rows} == {"2020-08-27"}
    expect(page.get_by_text("Satellite land surface temperature was observed on August 27, 2020.", exact=False)).to_be_visible()
    print("Desktop search and downloaded CSV: passed", flush=True)

    page.get_by_role("tab", name="Compare").press("Enter")
    expect(page.get_by_text("Choose neighborhoods from the filtered results")).to_be_visible()
    for index, label in enumerate(["Astoria (Central)", "Old Astoria-Hallets Point"], start=1):
        page.get_by_test_id("stMultiSelect").filter(has_text="Choose up to 8 neighborhoods").get_by_role("combobox").click()
        page.get_by_role("option", name=label, exact=False).click()
        page.wait_for_function(
            "count => document.querySelector('.js-plotly-plot')?.data?.[0]?.y?.length === count",
            arg=index,
        )
    page.keyboard.press("Escape")
    print("Selected two comparison rows", flush=True)
    search(page, "no matching neighborhood")
    expect(page.get_by_text("No neighborhoods match these filters.")).to_be_visible()
    print("Empty message visible", flush=True)
    page.get_by_role("button", name="Reset to all NYC").click()
    expect(field).to_be_hidden()
    page.get_by_role("tab", name="Overview").click()
    expect(page.get_by_test_id("stMetricValue").first).to_have_text("197")
    expect(page.get_by_role("heading", name="How scores are distributed")).to_be_visible()
    page.screenshot(path=DEST / "heatwise-overview.png")
    print("Desktop comparison and empty state: passed", flush=True)

    with page.expect_request("https://tile.openstreetmap.org/**"):
        page.get_by_role("tab", name="Map").click()
    expect(page.get_by_role("heading", name="Neighborhood map")).to_be_visible()
    expect(page.get_by_text("Gray areas provide NYC context.", exact=False)).to_be_visible()
    expect(page.get_by_role("link", name="NYC City Planning’s 2020 NTA dataset")).to_be_visible()
    canvas = page.locator("canvas.maplibregl-canvas")
    expect(canvas).to_be_visible(timeout=20_000)
    page.wait_for_function("Array.from(document.querySelectorAll('.js-plotly-plot')).some(plot => plot.data?.[1]?.locations?.length === 197)")
    page.get_by_text("View mapped scores as a table").click()
    expect(page.get_by_test_id("stDataFrame")).to_be_visible()
    page.get_by_text("View mapped scores as a table").click()
    page.get_by_role("heading", name="Neighborhood map").scroll_into_view_if_needed()
    page.screenshot(path=DEST / "heatwise-map.png")
    assert not errors, errors
    print("Desktop map canvas, 197 plotted keys, textual map table and no uncaught page errors: passed", flush=True)

    page.get_by_text("Map options", exact=True).click()
    streets = page.get_by_role("switch", name="Show streets and place names")
    expect(streets).to_be_checked()
    streets.press("Space")
    page.wait_for_function("""() => [...document.querySelectorAll('.js-plotly-plot')].some(plot =>
        !plot.layout?.map?.layers?.length && plot.data?.[0]?.locations?.length === 262)""")
    search(page, "astoria")
    page.get_by_role("button", name="Done", exact=True).click()
    page.wait_for_function("""() => [...document.querySelectorAll('.js-plotly-plot')].some(plot =>
        plot.data?.[0]?.name === 'NYC boundary reference'
        && plot.data[0].locations.length === 262 && plot.data[1]?.locations.length === 4)""")
    map_figure = page.get_by_role("figure", name="NYC boundary reference", exact=False)
    map_figure.screenshot(path=DEST / "heatwise-map-context.png")
    assert not errors, errors
    page.route("https://tile.openstreetmap.org/**", lambda route: route.abort())
    if not streets.is_visible():
        page.get_by_text("Map options", exact=True).click()
    with page.expect_request("https://tile.openstreetmap.org/**"):
        page.get_by_text("Show streets and place names", exact=True).click()
    expect(map_figure.locator("canvas.maplibregl-canvas")).to_be_visible()
    page.wait_for_function("""() => [...document.querySelectorAll('.js-plotly-plot')].some(plot =>
        plot.layout?.map?.layers?.length === 1 && plot.data?.[0]?.locations?.length === 262)""")
    page.get_by_text("Show streets and place names", exact=True).click()
    page.wait_for_function("""() => [...document.querySelectorAll('.js-plotly-plot')].some(plot =>
        !plot.layout?.map?.layers?.length && plot.data?.[0]?.locations?.length === 262)""")
    assert all(message == "Map error." for message in errors), errors
    errors.clear()
    print("Filtered city reference and street-tile failure fallback: passed", flush=True)

    mobile = browser.new_page(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    mobile.goto(BASE)
    expect(mobile.get_by_test_id("stMetricValue").first).to_have_text("197")
    assert mobile.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    selector = mobile.get_by_role("combobox", name="Search neighborhood or NTA code")
    mobile.get_by_text("Filter neighborhoods", exact=True).click()
    selector.scroll_into_view_if_needed()
    selector.fill("bx0101")
    choice = mobile.get_by_role("option", name=re.compile(r"\(BX0101\)$"))
    expect(choice).to_be_visible()
    choice.tap()
    expect(selector).to_have_value(re.compile(r".+ \(BX0101\)"))
    expect(mobile.get_by_test_id("stMetricValue").first).to_have_text("1")
    mobile.get_by_role("tab", name="Methods").click()
    expect(mobile.get_by_role("heading", name="How to interpret HVI")).to_be_visible()
    mobile.get_by_role("tab", name="Overview").click()
    expect(mobile.get_by_role("heading", name="How scores are distributed")).to_be_visible()
    mobile.evaluate("document.querySelector('[data-testid=stMain]').scrollTo(0, 0)")
    mobile.screenshot(path=DEST / "heatwise-mobile.png")
    print("390px mobile width, NTA search and Methods navigation: passed", flush=True)

    if "--extended" in sys.argv:
        page.get_by_role("button", name="Expand sidebar").click()
        page.get_by_text("Upload CSV", exact=True).click()
        uploader = page.locator("input[type=file]")
        uploader.set_input_files({"name": "bad.csv", "mimeType": "text/csv", "buffer": b"name,rank\nA,2\n"})
        expect(page.get_by_text("Invalid CSV:")).to_be_visible()
        uploader.set_input_files({
            "name": "valid.csv", "mimeType": "text/csv",
            "buffer": b"neighborhood,hvi,latitude,longitude,vegetation_pct\n=2+2,5,40.71,-73.95,30\nB,3,99,0,40\nC,3.5,40.6,-73.9,50\n",
        })
        expect(page.get_by_text("Skipped 1 invalid or duplicate rows.")).to_be_visible()
        expect(page.get_by_test_id("stMetricValue").first).to_have_text("2")
        page.get_by_role("tab", name="Overview").click()
        with page.expect_download() as upload_download:
            page.get_by_role("button", name="Download filtered CSV").click()
        with upload_download.value.path().open(encoding="utf-8") as exported:
            assert next(csv.DictReader(exported))["neighborhood"] == "'=2+2"
        page.get_by_role("tab", name="Compare").press("Enter")
        page.get_by_test_id("stMultiSelect").filter(has_text="Choose up to 8 neighborhoods").get_by_role("combobox").click()
        page.get_by_role("option", name="B", exact=True).click()
        page.keyboard.press("Escape")
        expect(page.get_by_text("Consult its source to learn how the scores were calculated.", exact=False)).to_be_visible()
        page.get_by_role("tab", name="Map").click()
        expect(page.get_by_text("Showing 1 of 2 records with valid supplied coordinates.")).to_be_visible()
        page.get_by_text("Fictional demo", exact=True).click()
        expect(page.get_by_text("Fictional demo with example scores.")).to_be_visible()
        expect(page.get_by_test_id("stMetricValue").first).to_have_text("6")
        expect(page.get_by_text("A map is available for the NYC dataset")).to_be_visible()
        print("Invalid upload, partial upload, coordinate validation, CSV formula handling and labeled offline demo: passed", flush=True)
    assert not errors, errors
    browser.close()
