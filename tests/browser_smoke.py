import csv
from pathlib import Path
import sys

from playwright.sync_api import expect, sync_playwright

BASE = "http://127.0.0.1:8766"
DEST = Path(sys.argv[1]).resolve()
DEST.mkdir(parents=True, exist_ok=True)


def search(page, query):
    field = page.get_by_role("textbox", name="Search neighborhood or NTA code")
    try:
        field.fill(query, timeout=10000)
        field.press("Enter")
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
    expect(page.get_by_text("HVI 1: 37, HVI 2: 40, HVI 3: 40, HVI 4: 40, HVI 5: 40")).to_be_visible()
    search(page, "astoria")
    expect(page.get_by_test_id("stMetricValue").first).to_have_text("4")
    with page.expect_download() as download_info:
        page.get_by_role("button", name="Download filtered CSV").click()
    download = download_info.value
    assert download.suggested_filename == "heatwise_filtered_results.csv"
    with download.path().open(encoding="utf-8") as exported:
        rows = list(csv.DictReader(exported))
    assert len(rows) == 4 and all("astoria" in row["neighborhood"].lower() for row in rows)
    assert {row["data_source"] for row in rows} == {"NYC official dataset"}
    assert {row["snapshot_downloaded"] for row in rows} == {"2026-12-08"}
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
    search(page, "")
    expect(page.get_by_test_id("stMetricValue").first).to_have_text("197")
    page.get_by_role("tab", name="Overview").click()
    expect(page.get_by_role("heading", name="How scores are distributed")).to_be_visible()
    page.screenshot(path=DEST / "heatwise-overview.png")
    print("Desktop comparison and empty state: passed", flush=True)

    page.get_by_role("tab", name="Map").click()
    expect(page.get_by_role("heading", name="Neighborhood map")).to_be_visible()
    canvas = page.locator("canvas.maplibregl-canvas")
    expect(canvas).to_be_visible(timeout=20_000)
    page.wait_for_function("Array.from(document.querySelectorAll('.js-plotly-plot')).some(plot => plot.data?.[0]?.locations?.length === 197)")
    page.get_by_text("View mapped scores as a table").click()
    expect(page.get_by_test_id("stDataFrame")).to_be_visible()
    page.get_by_text("View mapped scores as a table").click()
    page.get_by_role("heading", name="Neighborhood map").scroll_into_view_if_needed()
    page.screenshot(path=DEST / "heatwise-map.png")
    assert not errors, errors
    print("Desktop map canvas, 197 plotted keys, textual map table and no uncaught page errors: passed", flush=True)

    mobile = browser.new_page(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    mobile.goto(BASE)
    expect(mobile.get_by_test_id("stMetricValue").first).to_have_text("197")
    assert mobile.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    search(mobile, "BX0101")
    expect(mobile.get_by_test_id("stMetricValue").first).to_have_text("1")
    mobile.get_by_role("tab", name="Methods").click()
    expect(mobile.get_by_role("heading", name="How to interpret HVI")).to_be_visible()
    mobile.get_by_role("tab", name="Overview").click()
    expect(mobile.get_by_role("heading", name="How scores are distributed")).to_be_visible()
    mobile.evaluate("document.querySelector('[data-testid=stMain]').scrollTo(0, 0)")
    mobile.screenshot(path=DEST / "heatwise-mobile.png")
    print("390px mobile width, NTA search and Methods navigation: passed", flush=True)

    if "--extended" in sys.argv:
        page.get_by_text("Upload CSV", exact=True).click()
        uploader = page.locator("input[type=file]")
        uploader.set_input_files({"name": "bad.csv", "mimeType": "text/csv", "buffer": b"name,rank\nA,2\n"})
        expect(page.get_by_text("Invalid CSV:")).to_be_visible()
        uploader.set_input_files({
            "name": "valid.csv", "mimeType": "text/csv",
            "buffer": b"neighborhood,hvi,latitude,longitude\n=2+2,5,40.71,-73.95\nB,3,99,0\nC,3.5,40.6,-73.9\n",
        })
        expect(page.get_by_text("Skipped 1 invalid or duplicate rows.")).to_be_visible()
        expect(page.get_by_test_id("stMetricValue").first).to_have_text("2")
        page.get_by_role("tab", name="Overview").click()
        with page.expect_download() as upload_download:
            page.get_by_role("button", name="Download filtered CSV").click()
        with upload_download.value.path().open(encoding="utf-8") as exported:
            assert next(csv.DictReader(exported))["neighborhood"] == "'=2+2"
        page.get_by_role("tab", name="Map").click()
        expect(page.get_by_text("Showing 1 of 2 records with valid supplied coordinates.")).to_be_visible()
        page.get_by_text("Fictional demo", exact=True).click()
        expect(page.get_by_text("Fictional demo with example scores.")).to_be_visible()
        expect(page.get_by_test_id("stMetricValue").first).to_have_text("6")
        expect(page.get_by_text("A map is available for the NYC dataset")).to_be_visible()
        print("Invalid upload, partial upload, coordinate validation, CSV formula handling and labeled offline demo: passed", flush=True)
    assert not errors, errors
    browser.close()
