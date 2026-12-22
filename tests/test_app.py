
import pytest

from main import create_app


@pytest.fixture
def client(tmp_path):
    app = create_app(
        {
            "TESTING": True,
            "DATABASE": str(tmp_path / "test.sqlite3"),
        }
    )
    return app.test_client()


def sample_task(**overrides):
    task = {
        "title": "Study Python",
        "course": "CS",
        "due_date": "2026-12-15",
        "priority": "high",
        "status": "todo",
        "description": "Study Flask",
    }
    task.update(overrides)
    return task


def test_health_endpoint(client):
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json == {"status": "ok"}


def test_homepage(client):
    response = client.get("/")

    assert response.status_code == 200


def test_create_task(client):
    response = client.post("/api/tasks", json=sample_task())

    assert response.status_code == 201
    assert response.json["title"] == "Study Python"
    assert response.json["priority"] == "high"
    assert response.json["status"] == "todo"
    assert "id" in response.json


def test_list_tasks(client):
    client.post("/api/tasks", json=sample_task())

    response = client.get("/api/tasks")

    assert response.status_code == 200
    assert len(response.json) == 1
    assert response.json[0]["title"] == "Study Python"


def test_search_tasks(client):
    client.post("/api/tasks", json=sample_task())
    client.post("/api/tasks", json=sample_task(title="Math homework", course="Math"))

    response = client.get("/api/tasks?search=Python")

    assert response.status_code == 200
    assert len(response.json) == 1
    assert response.json[0]["title"] == "Study Python"


def test_filter_tasks_by_status(client):
    client.post("/api/tasks", json=sample_task(status="todo"))
    client.post("/api/tasks", json=sample_task(title="Finished", status="done"))

    response = client.get("/api/tasks?status=done")

    assert response.status_code == 200
    assert len(response.json) == 1
    assert response.json[0]["status"] == "done"


def test_create_task_rejects_empty_title(client):
    response = client.post("/api/tasks", json=sample_task(title="  "))

    assert response.status_code == 400
    assert "error" in response.json


def test_create_task_rejects_invalid_priority(client):
    response = client.post("/api/tasks", json=sample_task(priority="urgent"))

    assert response.status_code == 400


def test_create_task_rejects_invalid_date(client):
    response = client.post("/api/tasks", json=sample_task(due_date="2026-02-30"))

    assert response.status_code == 400


def test_create_task_rejects_unknown_fields(client):
    response = client.post("/api/tasks", json=sample_task(extra="invalid"))

    assert response.status_code == 400


def test_update_task(client):
    created = client.post("/api/tasks", json=sample_task())
    task_id = created.json["id"]

    response = client.patch(
        f"/api/tasks/{task_id}",
        json={"status": "done", "title": "Finished Python"},
    )

    assert response.status_code == 200
    assert response.json["status"] == "done"
    assert response.json["title"] == "Finished Python"


def test_update_task_rejects_empty_payload(client):
    created = client.post("/api/tasks", json=sample_task())

    response = client.patch(f"/api/tasks/{created.json['id']}", json={})

    assert response.status_code == 400


def test_update_nonexistent_task(client):
    response = client.patch("/api/tasks/999", json={"status": "done"})

    assert response.status_code == 404


def test_delete_task(client):
    created = client.post("/api/tasks", json=sample_task())
    task_id = created.json["id"]

    response = client.delete(f"/api/tasks/{task_id}")

    assert response.status_code == 204

    listing = client.get("/api/tasks")
    assert listing.json == []


def test_delete_nonexistent_task(client):
    response = client.delete("/api/tasks/999")

    assert response.status_code == 404


# NEW FEATURE: Priority filtering tests

def test_filter_tasks_by_priority(client):
    client.post("/api/tasks", json=sample_task(priority="high"))
    client.post(
        "/api/tasks",
        json=sample_task(title="Math homework", priority="low"),
    )
    client.post(
        "/api/tasks",
        json=sample_task(title="English homework", priority="medium"),
    )

    response = client.get("/api/tasks?priority=high")

    assert response.status_code == 200
    assert len(response.json) == 1
    assert response.json[0]["priority"] == "high"


def test_filter_tasks_rejects_invalid_priority(client):
    response = client.get("/api/tasks?priority=urgent")

    assert response.status_code == 400
    assert "error" in response.json
