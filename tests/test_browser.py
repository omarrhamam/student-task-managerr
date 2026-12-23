"""Browser tests: open the real page in Chrome and use it like a student does.

They are skipped on computers without Playwright or Chrome.
GitHub Actions has both, so there they always run.
"""

import csv
import os
from datetime import date
from threading import Thread

import pytest
from werkzeug.serving import make_server

from main import create_app

playwright = pytest.importorskip("playwright.sync_api")


@pytest.fixture(scope="module")
def browser():
    with playwright.sync_playwright() as tools:
        try:
            chrome = tools.chromium.launch(channel="chrome")
        except playwright.Error:
            if os.environ.get("CI"):
                raise
            pytest.skip("Google Chrome is not installed")
        yield chrome
        chrome.close()


@pytest.fixture
def page(browser, tmp_path):
    """The home page of a running app with an empty database."""
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.sqlite3")})
    server = make_server("127.0.0.1", 0, app, threaded=True)
    Thread(target=server.serve_forever, daemon=True).start()

    context = browser.new_context(
        base_url=f"http://127.0.0.1:{server.server_port}", color_scheme="light", locale="en-US"
    )
    context.route("https://fonts.googleapis.com/**", lambda route: route.abort())
    page = context.new_page()
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto("/")
    yield page

    context.close()
    server.shutdown()
    assert errors == [], "The page reported JavaScript errors"


def add_task(page, title, **fields):
    page.click("#add-task-button")
    page.fill("#task-title", title)
    for name, value in fields.items():
        if name in ("priority", "status"):
            page.select_option(f"#task-{name}", value)
        else:
            page.fill(f"#task-{name.replace('_', '-')}", value)
    page.click("#task-form [type=submit]")
    playwright.expect(page.locator(".task-name", has_text=title).first).to_be_visible()


def expect_tasks(page, *titles):
    playwright.expect(page.locator(".task-name")).to_have_text(list(titles))


def test_add_complete_and_delete_a_task(page):
    page.on("dialog", lambda dialog: dialog.accept())
    add_task(page, "Lab report", course="Biology")

    page.click(".task-check")
    playwright.expect(page.locator("#done-stat")).to_have_text("1")

    page.click(".delete-action")
    expect_tasks(page)


def test_search_and_priority_filter(page):
    add_task(page, "Math sheet", priority="high")
    add_task(page, "Math quiz", priority="low")
    add_task(page, "Essay", priority="high")

    page.fill("#search-input", "math")
    page.select_option("#priority-filter", "high")

    expect_tasks(page, "Math sheet")


def test_sort_by_priority(page):
    add_task(page, "Low", priority="low")
    add_task(page, "High", priority="high")
    add_task(page, "Medium", priority="medium")

    page.select_option("#sort-button", "priority_desc")
    expect_tasks(page, "High", "Medium", "Low")

    page.select_option("#sort-button", "priority_asc")
    expect_tasks(page, "Low", "Medium", "High")


def test_duplicate_then_delete_completed_tasks(page):
    page.on("dialog", lambda dialog: dialog.accept())
    add_task(page, "Essay", status="done")

    page.click(".duplicate-action")
    playwright.expect(page.locator(".task-name")).to_have_count(2)

    page.click("#delete-completed-tasks")
    playwright.expect(page.locator(".task-name")).to_have_count(1)
    playwright.expect(page.locator("#done-stat")).to_have_text("0")


def test_calendar_shows_a_task_on_its_due_date(page):
    today = date.today().isoformat()
    add_task(page, "Quiz", due_date=today)

    page.click('[data-view="calendar"]')

    playwright.expect(page.locator(f'[data-date="{today}"] .calendar-task')).to_have_text("Quiz")


def test_dark_mode_is_remembered(page):
    root = page.locator("html")
    playwright.expect(root).to_have_attribute("data-theme", "light")

    page.click("#theme-toggle")
    page.reload()

    playwright.expect(root).to_have_attribute("data-theme", "dark")


def test_csv_export_keeps_arabic_text(page):
    add_task(page, "مذاكرة الفيزياء", course="Physics")

    with page.expect_download() as download:
        page.click("#export-csv-button")

    with open(download.value.path(), encoding="utf-8-sig", newline="") as file:
        rows = list(csv.reader(file))
    assert rows[1][:2] == ["مذاكرة الفيزياء", "Physics"]
