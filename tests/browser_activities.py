"""Run only against a local HeatWise preview. Uses isolated synthetic QA data."""
import csv
import io
import json
import os
from pathlib import Path
import sys

from playwright.sync_api import expect, sync_playwright
from pypdf import PdfReader

BASE = os.getenv("HEATWISE_URL", "http://127.0.0.1:8766")
DEST = Path(sys.argv[1])
DEST.mkdir(parents=True, exist_ok=True)
PROJECT = "QA ONLY - example activity"
RENAMED = "QA ONLY - renamed project"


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
    expect(desk.get_by_text(f"Linked project — {PROJECT}", exact=True)).to_be_visible()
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
    restore = desk.get_by_text("Back up or restore activities", exact=True)
    details = desk.get_by_test_id("stExpander").filter(has_text="Back up or restore activities")
    if not details.get_by_text("Download activity backup (JSON)", exact=True).is_visible():
        restore.click()
    uploader = details.locator("input[type=file]")
    restore_button = desk.get_by_role("button", name="Restore activity backup")
    confirmation = desk.get_by_role("checkbox", name="Replace my current activity list with this backup")

    def upload_backup(name, data):
        with desk.expect_response(lambda response: "/upload_file/" in response.url and response.request.method == "PUT") as uploaded:
            uploader.set_input_files({"name": name, "mimeType": "application/json", "buffer": data})
        assert uploaded.value.ok

    upload_backup("invalid.json", b"{")
    expect(desk.get_by_text("The backup is not valid UTF-8 JSON.")).to_be_visible()
    expect(restore_button).to_have_count(0)
    current = download(desk, "Download activity backup (JSON)")
    assert json.loads(current)["activities"][0]["participants"] == 7

    upload_backup("backup.json", backup)
    expect(desk.get_by_text("This backup contains 1 activity.")).to_be_visible()
    expect(desk.get_by_text("Restoring will replace 1 activity currently in this session.", exact=False)).to_be_visible()
    expect(restore_button).to_be_disabled()
    confirmation.press("Space")
    expect(restore_button).to_be_enabled()
    desk.get_by_text("This backup contains 1 activity.").evaluate("label => label.scrollIntoView({block: 'center'})")
    desk.screenshot(path=DEST / "heatwise-backup-preview-qa.png")

    empty = json.loads(backup)
    empty["activities"] = []
    upload_backup("empty.json", json.dumps(empty).encode("utf-8"))
    expect(desk.get_by_text("This backup contains 0 activities.")).to_be_visible()
    expect(confirmation).not_to_be_checked()
    expect(restore_button).to_be_disabled()
    upload_backup("backup.json", backup)
    expect(desk.get_by_text("This backup contains 1 activity.")).to_be_visible()
    expect(restore_button).to_be_disabled()
    confirmation.press("Space")
    restore_button.click()
    expect(desk.get_by_text("Restored 1 activity.")).to_be_visible()
    navigate(desk, "Community Impact")
    expect(desk.get_by_test_id("stMetricValue")).to_have_text(["1", "0", "2", "Unknown"])
    desk.get_by_test_id("stMultiSelect").filter(has_text="Filter by activity type").get_by_role("combobox").click()
    desk.get_by_role("option", name="Community meeting", exact=True).click()
    desk.keyboard.press("Escape")
    expect(desk.get_by_text("No activities match these filters.", exact=False)).to_be_visible()

    navigate(desk, "Project Planner")
    title = desk.get_by_role("textbox", name="Project title")
    title.fill(RENAMED)
    title.press("Tab")
    proposed = desk.get_by_role("textbox", name="Proposed activities")
    proposed.fill("QA ONLY. Compare two example sites.")
    proposed.press("Tab")
    desk.get_by_text("Save or reopen editable project", exact=True).click()
    desk.get_by_role("button", name="Prepare editable project file").click()
    project_file = download(desk, "Download editable project (JSON)")
    project_data = json.loads(project_file)
    assert project_data["draft"]["title"] == RENAMED
    linked, = project_data["activities"]
    assert linked["project_id"] == project_data["project_id"] == json.loads(backup)["activities"][0]["project_id"]
    proposed.fill("QA ONLY. Further unsaved edits.")
    proposed.press("Tab")
    expect(desk.get_by_role("button", name="Download editable project (JSON)")).to_have_count(0)
    navigate(desk, "Community Impact")
    choose(desk, "Filter by related project", RENAMED)
    expect(desk.get_by_test_id("stMetricValue").first).to_have_text("1")
    navigate(desk, "Activity Tracker")
    choose(desk, "Activity to edit or delete", "Shade assessment")
    desk.get_by_text("Delete selected activity", exact=True).click()
    confirm(desk, "Confirm deleting this record")
    desk.get_by_role("button", name="Delete activity").click()
    expect(desk.get_by_text("No activity records in this session.")).to_be_visible()
    print("Desktop planner, filters, CSV, CRUD, backup preview, confirmation reset, and invalid/valid restore passed.", flush=True)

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

    reopened = browser.new_page(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    reopened.goto(BASE)
    navigate(reopened, "Project Planner")
    reopened.get_by_text("Save or reopen editable project", exact=True).click()
    project_input = reopened.get_by_test_id("stFileUploader").locator("input[type=file]")
    project_input.set_input_files({"name": "bad.json", "mimeType": "application/json", "buffer": b"{}"})
    expect(reopened.get_by_text("Choose a HeatWise editable project JSON file.")).to_be_visible()
    project_input.set_input_files({"name": "project.json", "mimeType": "application/json", "buffer": project_file})
    expect(reopened.get_by_text(f"Project to open — {RENAMED}", exact=True)).to_be_visible()
    open_project = reopened.get_by_role("button", name="Open editable project")
    expect(open_project).to_be_disabled()
    confirm(reopened, "Replace the current draft with this project")
    open_project.click()
    expect(reopened.get_by_role("textbox", name="Project title")).to_have_value(RENAMED)
    expect(reopened.get_by_role("textbox", name="Proposed activities")).to_have_value("QA ONLY. Compare two example sites.")
    reopened.get_by_text("Project progress report", exact=True).click()
    expect(reopened.get_by_text("Draft excerpts omitted for sharing.")).to_be_visible()
    reopened.get_by_role("button", name="Prepare progress PDF").click()
    expect(reopened.get_by_role("button", name="Download progress report (PDF)")).to_be_visible()
    confirm(reopened, "Include draft excerpts")
    expect(reopened.get_by_role("button", name="Download progress report (PDF)")).to_have_count(0)
    reopened.get_by_role("button", name="Prepare progress PDF").click()
    progress_pdf = download(reopened, "Download progress report (PDF)")
    page, = PdfReader(io.BytesIO(progress_pdf)).pages
    progress_text = " ".join(page.extract_text().split())
    for phrase in (RENAMED, "Compare two example sites", "1 self-reported activity", "Unknown"):
        assert phrase in progress_text
    assert "Checked two example locations" not in progress_text
    (DEST / "heatwise-project-progress-qa.pdf").write_bytes(progress_pdf)
    assert reopened.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    navigate(reopened, "Community Impact")
    choose(reopened, "Filter by related project", RENAMED)
    expect(reopened.get_by_test_id("stMetricValue")).to_have_text(["1", "0", "2", "Unknown"])
    print("Editable project download, rename-stable link, reopen, and report preview/PDF at 390px passed.", flush=True)
    browser.close()
