import pytest

from main import create_app


@pytest.fixture
def client(tmp_path):
    app = create_app({
        "TESTING": True,
        "DATABASE": str(tmp_path / "duplicate.sqlite3"),
    })

    return app.test_client()


def create_task(client, **overrides):
    payload = {
        "title": "Math assignment",
        "course": "Mathematics",
        "due_date": "2026-12-15",
        "priority": "high",
        "status": "done",
        "description": "Solve chapter four",
    }

    payload.update(overrides)

    response = client.post("/api/tasks", json=payload)
    assert response.status_code == 201

    return response.json


def test_duplicate_task_copies_fields_and_resets_status(client):
    original = create_task(client)

    response = client.post(
        f"/api/tasks/{original['id']}/duplicate"
    )

    assert response.status_code == 201

    duplicate = response.json

    assert duplicate["id"] != original["id"]
    assert duplicate["status"] == "todo"

    for field in [
        "title", "course", "due_date", "priority", "description"
    ]:
        assert duplicate[field] == original[field]

    tasks = client.get("/api/tasks").json

    assert len(tasks) == 2
    assert next(
        task for task in tasks if task["id"] == original["id"]
    )["status"] == "done"


def test_duplicate_task_without_deadline(client):
    original = create_task(
        client,
        due_date=None,
        status="in_progress",
    )

    response = client.post(
        f"/api/tasks/{original['id']}/duplicate"
    )

    assert response.status_code == 201
    assert response.json["due_date"] is None
    assert response.json["status"] == "todo"


def test_duplicate_nonexistent_task(client):
    response = client.post("/api/tasks/999/duplicate")

    assert response.status_code == 404
    assert "error" in response.json


def test_duplicated_task_can_be_edited_independently(client):
    original = create_task(client)

    duplicate = client.post(
        f"/api/tasks/{original['id']}/duplicate"
    ).json

    response = client.patch(
        f"/api/tasks/{duplicate['id']}",
        json={"title": "Edited copy"},
    )

    assert response.status_code == 200

    tasks = {
        task["id"]: task
        for task in client.get("/api/tasks").json
    }

    assert tasks[original["id"]]["title"] == "Math assignment"
    assert tasks[duplicate["id"]]["title"] == "Edited copy"