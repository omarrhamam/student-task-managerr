import pytest

from main import create_app


@pytest.fixture
def client(tmp_path):
    return create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.sqlite3")}).test_client()


def test_homepage_has_both_views_and_starts_on_the_list(client):
    page = client.get("/").get_data(as_text=True)

    assert 'data-view="list" aria-pressed="true"' in page
    assert 'data-view="calendar" aria-pressed="false"' in page
    assert 'id="calendar" hidden' in page


@pytest.mark.parametrize("filename", ["calendar-view.js", "calendar-view.css"])
def test_calendar_files_are_linked_and_served(client, filename):
    page = client.get("/").get_data(as_text=True)

    assert f"/static/{filename}" in page
    assert client.get(f"/static/{filename}").status_code == 200


def test_api_gives_the_calendar_the_due_date_it_needs(client):
    client.post("/api/tasks", json={"title": "Quiz", "due_date": "2026-12-28"})
    client.post("/api/tasks", json={"title": "Someday"})

    due_dates = {task["title"]: task["due_date"] for task in client.get("/api/tasks").json}

    assert due_dates == {"Quiz": "2026-12-28", "Someday": None}
