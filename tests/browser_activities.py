"""Run only against a local HeatWise preview. Uses isolated synthetic QA data."""
import csv
import io
import json
import os
from pathlib import Path
import sys

from playwright.sync_api import expect, sync_playwright

BASE = os.getenv("HEATWISE_URL", "http://127.0.0.1:8766")
DEST = Path(sys.argv[1])
DEST.mkdir(parents=True, exist_ok=True)
PROJECT = "QA ONLY - example activity"


def navigate(page, view):
    page.get_by_test_id("stRadio").filter(has_text="Explore HeatWise").get_by_text(view, exact=True).click()


def choose(page, name, option):
    box = page.get_by_role("combobox", name=name)
    box.scroll_into_view_if_needed()
    box.click()
    if name in {"Project neighborhood", "Activity neighborhood"}:
        box.fill(option)
    candidate = page.get_by_role("option", name=option, exact=False)
    expect(candidate).to_be_visible()
    if name == "Activity to edit or delete":
        box.press("ArrowDown")
        box.press("Enter")
    else:
        candidate.click()


def download(page, label):
    with page.expect_download() as saved:
        page.get_by_role("button", name=label).click()
    item = saved.value
    assert item.failure() is None
    return item.path().read_bytes()


def confirm(page, label):
    box = page.get_by_role("checkbox", name=label)
    expect(box).to_be_visible()
    box.press("Space")


with sync_playwright() as engine:
    browser = engine.chromium.launch(channel="chrome")
    desk = browser.new_page(viewport={"width": 1440, "height": 1120}, accept_downloads=True)
    desk.set_default_timeout(12000)
    desk.goto(BASE)
    navigate(desk, "Project Planner")
    choose(desk, "Project neighborhood", "QN0103")
    title = desk.get_by_role("textbox", name="Project title")
    title.fill(PROJECT)
    title.press("Tab")
    desk.get_by_role("button", name="Start activity from this draft").click()
    expect(desk.get_by_text("No activity records in this session.")).to_be_visible()
    expect(desk.get_by_role("textbox", name="Related project title (optional)")).to_have_value(PROJECT)
    description = desk.get_by_role("textbox", name="What happened?")
    description.fill("QA ONLY. Checked two example locations.")
    desk.get_by_role("textbox", name="Reported participants").fill("0")
    desk.get_by_role("textbox", name="Locations assessed").fill("2")
    desk.get_by_role("heading", name="Activity Tracker", exact=True).evaluate(
        "heading => heading.scrollIntoView({block: 'start'})"
    )
    desk.screenshot(path=DEST / "heatwise-v05-tracker-qa.png")
    desk.get_by_role("button", name="Save activity").click()
    expect(desk.get_by_text("Confirm that this activity took place.", exact=True)).to_be_visible()
    confirm(desk, "I confirm this activity took place")
    desk.get_by_role("button", name="Save activity").click()
    expect(desk.get_by_text("Activity saved as self-reported.")).to_be_visible()

    navigate(desk, "Community Impact")
    expect(desk.get_by_test_id("stMetricValue")).to_have_text(["1", "0", "2", "Unknown"])
    choose(desk, "Filter by related project", PROJECT)
    expect(desk.get_by_role("combobox", name="Filter by related project")).to_be_visible()
    expect(desk.locator(".js-plotly-plot")).to_have_count(2)
    desk.screenshot(path=DEST / "heatwise-v05-impact-qa.png")
    summary = download(desk, "Download filtered summary (CSV)")
    row, = list(csv.DictReader(io.StringIO(summary.decode())))
    assert row["participants"] == "0" and row["locations"] == "2" and row["materials"] == ""
    assert row["provenance"] == "Self-reported completed activity"

    navigate(desk, "Activity Tracker")
    desk.get_by_text("Back up or restore activities", exact=True).click()
    backup = download(desk, "Download activity backup (JSON)")
    assert json.loads(backup)["activities"][0]["project"] == PROJECT
    desk.get_by_text("Back up or restore activities", exact=True).click()
    choose(desk, "Activity to edit or delete", "Shade assessment")
    expect(desk.get_by_role("heading", name="Edit activity", exact=True)).to_be_visible()
    desk.get_by_role("textbox", name="Reported participants").fill("7")
    confirm(desk, "I confirm this activity took place")
    desk.get_by_role("button", name="Save activity").click()
    expect(desk.get_by_text("Activity saved as self-reported.")).to_be_visible()
    navigate(desk, "Community Impact")
    expect(desk.get_by_test_id("stMetricValue").nth(1)).to_have_text("7")

    navigate(desk, "Activity Tracker")
    choose(desk, "Activity to edit or delete", "Shade assessment")
    desk.get_by_text("Delete selected activity", exact=True).click()
    confirm(desk, "Confirm deleting this record")
    desk.get_by_role("button", name="Delete activity").click()
    expect(desk.get_by_text("No activity records in this session.")).to_be_visible()

    restore = desk.get_by_text("Back up or restore activities", exact=True)
    details = desk.get_by_test_id("stExpander").filter(has_text="Back up or restore activities")
    if not details.get_by_text("Download activity backup (JSON)", exact=True).is_visible():
        restore.click()
    uploader = details.locator("input[type=file]")
    with desk.expect_response(lambda response: "/upload_file/" in response.url and response.request.method == "PUT") as uploaded:
        uploader.set_input_files({"name": "invalid.json", "mimeType": "application/json", "buffer": b"{"})
    assert uploaded.value.ok
    expect(details.get_by_text("Replace my current activity list with this backup")).to_be_attached()
    if not details.get_by_text("Replace my current activity list with this backup").is_visible():
        restore.click()
    expect(details.get_by_text("invalid.json", exact=True)).to_be_visible()
    confirm(desk, "Replace my current activity list with this backup")
    desk.get_by_role("button", name="Restore activity backup").click()
    expect(desk.get_by_text("The backup is not valid UTF-8 JSON.")).to_be_visible()
    expect(desk.get_by_text("No activity records in this session.")).to_be_visible()
    uploader.set_input_files({"name": "backup.json", "mimeType": "application/json", "buffer": backup})
    expect(details.get_by_text("backup.json", exact=True)).to_be_visible()
    desk.get_by_role("button", name="Restore activity backup").click()
    expect(desk.get_by_text("Restored 1 self-reported activity records.")).to_be_visible()
    navigate(desk, "Community Impact")
    expect(desk.get_by_test_id("stMetricValue")).to_have_text(["1", "0", "2", "Unknown"])
    desk.get_by_test_id("stMultiSelect").filter(has_text="Filter by activity type").get_by_role("combobox").click()
    desk.get_by_role("option", name="Community meeting", exact=True).click()
    desk.keyboard.press("Escape")
    expect(desk.get_by_text("No activities match these filters.", exact=False)).to_be_visible()
    print("Desktop planner, explicit save, filters, summary CSV, edit, delete, and invalid/valid backup restore passed.", flush=True)

    phone = browser.new_page(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    phone.goto(BASE)
    navigate(phone, "Community Impact")
    expect(phone.get_by_text("No activity records yet.", exact=False)).to_be_visible()
    navigate(phone, "Activity Tracker")
    choose(phone, "Activity neighborhood", "QN0171")
    phone.get_by_role("textbox", name="What happened?").fill("QA ONLY. Tested an unscored statistical area.")
    confirm(phone, "I confirm this activity took place")
    phone.get_by_role("button", name="Save activity").press("Enter")
    expect(phone.get_by_text("Activity saved as self-reported.")).to_be_visible()
    navigate(phone, "Community Impact")
    expect(phone.get_by_test_id("stMetricValue")).to_have_text(["1", "Unknown", "Unknown", "Unknown"])
    assert phone.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    assert phone.get_by_test_id("stRadio").filter(has_text="Explore HeatWise").evaluate(
        "nav => [...nav.querySelectorAll('label')].every(label => label.getBoundingClientRect().right <= innerWidth)"
    )
    phone.get_by_text("Recorded activities", exact=True).evaluate(
        "label => label.scrollIntoView({block: 'center'})"
    )
    phone.screenshot(path=DEST / "heatwise-v05-impact-mobile-qa.png")
    print("Mobile isolated session, keyboard save, unknown metrics and page width passed.", flush=True)
    browser.close()
