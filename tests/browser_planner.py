"""Browser checks for the map and community planning workflow."""
import os
from pathlib import Path
import sys

from playwright.sync_api import expect, sync_playwright
from pypdf import PdfReader

BASE = os.getenv("HEATWISE_URL", "http://127.0.0.1:8766")
DEST = Path(sys.argv[1])
DEST.mkdir(parents=True, exist_ok=True)


def navigate(page, name):
    page.get_by_test_id("stRadio").filter(has_text="Explore HeatWise").get_by_text(name, exact=True).click()


def choose_area(page, name, code):
    selector = page.get_by_role("combobox", name=name)
    selector.scroll_into_view_if_needed()
    selector.click()
    selector.fill(code)
    selector.press("ArrowDown")
    expect(page.get_by_role("option", name=code, exact=False)).to_be_visible()
    selector.press("Enter")


def check_map(browser):
    phone = browser.new_page(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    phone.set_default_timeout(12000)
    phone.goto(BASE)
    expect(phone.get_by_test_id("stMetricValue").first).to_have_text("197")
    phone.get_by_role("tab", name="Map", exact=True).click()
    expect(phone.locator("canvas.maplibregl-canvas")).to_be_visible(timeout=20000)
    phone.get_by_text("Map options", exact=True).click()
    choose_area(phone, "Highlight a mapped neighborhood", "QN0103")
    expect(phone.get_by_text("Selected: Astoria (Central) (QN0103)", exact=False)).to_be_visible()
    expect(phone.get_by_text("2021 tree canopy: 13.69%", exact=False)).to_be_visible()
    selected_map = phone.get_by_role("figure", name="Selected outline: Astoria (Central) (QN0103)", exact=False)
    canvas = selected_map.locator("canvas.maplibregl-canvas")
    expect(canvas).to_be_visible(timeout=20000)
    phone.wait_for_function("""() => {
        const data = [...document.querySelectorAll('.js-plotly-plot')].find(
            plot => plot.data?.[0]?.name === 'NYC boundary reference'
        )?.data;
        return data?.[0].locations.length === 262 && data[1]?.locations.length === 197
            && data[3]?.name === 'Selected neighborhood outline';
    }""")
    assert phone.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    canvas.evaluate(
        "canvas => document.querySelector('[data-testid=stMain]').scrollTop += canvas.getBoundingClientRect().top - 260"
    )
    phone.screenshot(path=DEST / "heatwise-v04-map-mobile.png")
    phone.get_by_role("button", name="Open selected neighborhood profile").click()
    expect(phone.get_by_role("heading", name="Astoria (Central)", exact=True)).to_be_visible()
    expect(phone.get_by_test_id("stMetricValue").nth(1)).to_have_text("13.69%")
    phone.get_by_role("button", name="Plan a project for this neighborhood").press("Enter")
    expect(phone.get_by_role("heading", name="Community Project Planner", exact=True)).to_be_visible()
    expect(phone.get_by_text("2021 tree canopy: 13.69%", exact=False)).to_be_visible()
    assert phone.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    assert phone.get_by_test_id("stRadio").filter(has_text="Explore HeatWise").evaluate(
        "nav => [...nav.querySelectorAll('label')].every(label => label.getBoundingClientRect().right <= innerWidth)"
    )
    phone.get_by_text("Reset options", exact=True).click()
    phone.get_by_role("checkbox", name="I want to discard my edits").press("Space")
    phone.get_by_role("button", name="Reset draft").press("Enter")
    expect(phone.get_by_text("Choose a neighborhood.", exact=True)).to_be_visible()
    assert not phone.get_by_role("button", name="Download draft proposal (PDF)").count()

    print("Mobile map selection, profile-to-planner keyboard navigation, and confirmed reset passed.", flush=True)
    phone.close()


def check_planner(browser):
    page = browser.new_page(viewport={"width": 1440, "height": 1200}, accept_downloads=True)
    page.set_default_timeout(12000)
    page.goto(BASE)
    navigate(page, "Project Planner")
    expect(page.get_by_text("Choose a neighborhood.", exact=True)).to_be_visible()
    choose_area(page, "Project neighborhood", "QN0103")
    expect(page.get_by_text("2021 tree canopy: 13.69%", exact=False)).to_be_visible()
    choose_area(page, "Project category", "Extreme-heat awareness")
    expect(page.get_by_role("textbox", name="Project title")).to_have_value("Neighborhood shade assessment")
    page.get_by_role("button", name="Apply selected template").click()
    title = page.get_by_role("textbox", name="Project title")
    expect(title).to_have_value("Neighborhood heat awareness campaign")
    title.fill("Astoria heat awareness draft")
    title.press("Tab")
    activity = page.get_by_role("textbox", name="Proposed activities")
    activity.fill("Review city heat guidance with the school club. Test a sample handout for clarity.")
    activity.press("Tab")
    navigate(page, "Research methods")
    navigate(page, "Project Planner")
    expect(page.get_by_role("textbox", name="Project title")).to_have_value("Astoria heat awareness draft")
    expect(page.get_by_role("textbox", name="Proposed activities")).to_have_value(
        "Review city heat guidance with the school club. Test a sample handout for clarity."
    )
    page.get_by_role("heading", name="Community Project Planner").scroll_into_view_if_needed()
    page.screenshot(path=DEST / "heatwise-v04-planner.png")
    page.get_by_role("button", name="Prepare draft proposal").click()
    expect(page.get_by_role("button", name="Download draft proposal (PDF)")).to_be_visible()
    with page.expect_download() as out:
        page.get_by_role("button", name="Download draft proposal (PDF)").click()
    download = out.value
    assert download.failure() is None, (download.failure(), download.suggested_filename)
    assert download.suggested_filename == "heatwise-qn0103-draft-proposal.pdf", download.suggested_filename
    destination = DEST / "heatwise-qn0103-draft-proposal.pdf"
    download.save_as(destination)
    pdf = PdfReader(destination)
    text = " ".join(" ".join(part.extract_text().split()) for part in pdf.pages)
    for value in ["Astoria heat awareness draft", "13.69%", "2 of 5", "school club",
                  "Not an Approved or Completed Project", "Partner participation is unconfirmed."]:
        assert value in text, value
    final_title = page.get_by_role("textbox", name="Project title")
    final_title.fill("A new unsaved revision")
    final_title.press("Tab")
    expect(page.get_by_role("button", name="Download draft proposal (PDF)")).to_have_count(0)
    print(f"Desktop template, edited activity, navigation persistence and {len(pdf.pages)}-page proposal passed.", flush=True)
    page.close()


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(channel="chrome")
    check_map(browser)
    check_planner(browser)
    browser.close()
