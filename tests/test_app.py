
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
# NEW FEATURE: Due-date range filtering tests

def test_filter_tasks_by_date_range(client):
    client.post(
        "/api/tasks",
        json=sample_task(title="Early task", due_date="2026-12-01"),
    )
    client.post(
        "/api/tasks",
        json=sample_task(title="Matching task", due_date="2026-12-15"),
    )
    client.post(
        "/api/tasks",
        json=sample_task(title="Late task", due_date="2026-12-30"),
    )

    response = client.get(
        "/api/tasks?due_from=2026-12-10&due_to=2026-12-20"
    )

    assert response.status_code == 200
    assert len(response.json) == 1
    assert response.json[0]["title"] == "Matching task"


def test_filter_tasks_by_start_date(client):
    client.post(
        "/api/tasks",
        json=sample_task(title="Early task", due_date="2026-12-01"),
    )
    client.post(
        "/api/tasks",
        json=sample_task(title="Later task", due_date="2026-12-20"),
    )

    response = client.get("/api/tasks?due_from=2026-12-10")

    assert response.status_code == 200
    assert len(response.json) == 1
    assert response.json[0]["title"] == "Later task"


def test_filter_tasks_by_end_date(client):
    client.post(
        "/api/tasks",
        json=sample_task(title="Early task", due_date="2026-12-01"),
    )
    client.post(
        "/api/tasks",
        json=sample_task(title="Later task", due_date="2026-12-20"),
    )

    response = client.get("/api/tasks?due_to=2026-12-10")

    assert response.status_code == 200
    assert len(response.json) == 1
    assert response.json[0]["title"] == "Early task"


def test_date_filter_includes_boundary_dates(client):
    client.post(
        "/api/tasks",
        json=sample_task(title="Start task", due_date="2026-12-10"),
    )
    client.post(
        "/api/tasks",
        json=sample_task(title="End task", due_date="2026-12-20"),
    )

    response = client.get(
        "/api/tasks?due_from=2026-12-10&due_to=2026-12-20"
    )

    assert response.status_code == 200
    assert len(response.json) == 2


def test_date_filter_same_start_and_end(client):
    client.post(
        "/api/tasks",
        json=sample_task(title="Matching task", due_date="2026-12-15"),
    )
    client.post(
        "/api/tasks",
        json=sample_task(title="Other task", due_date="2026-12-16"),
    )

    response = client.get(
        "/api/tasks?due_from=2026-12-15&due_to=2026-12-15"
    )

    assert response.status_code == 200
    assert len(response.json) == 1
    assert response.json[0]["title"] == "Matching task"


def test_date_filter_rejects_invalid_start_date(client):
    response = client.get("/api/tasks?due_from=2026-02-30")

    assert response.status_code == 400
    assert "error" in response.json


def test_date_filter_rejects_invalid_end_date(client):
    response = client.get("/api/tasks?due_to=invalid-date")

    assert response.status_code == 400
    assert "error" in response.json


def test_date_filter_rejects_reversed_range(client):
    response = client.get(
        "/api/tasks?due_from=2026-12-20&due_to=2026-12-10"
    )

    assert response.status_code == 400
    assert "error" in response.json


def test_date_filter_excludes_tasks_without_due_date(client):
    client.post(
        "/api/tasks",
        json=sample_task(title="Undated task", due_date=None),
    )
    client.post(
        "/api/tasks",
        json=sample_task(title="Dated task", due_date="2026-12-15"),
    )

    response = client.get(
        "/api/tasks?due_from=2026-12-01&due_to=2026-12-31"
    )

    assert response.status_code == 200
    assert len(response.json) == 1
    assert response.json[0]["title"] == "Dated task"


def test_date_filter_combined_with_other_filters(client):
    client.post(
        "/api/tasks",
        json=sample_task(
            title="Python assignment",
            priority="high",
            status="todo",
            due_date="2026-12-15",
        ),
    )
    client.post(
        "/api/tasks",
        json=sample_task(
            title="Python homework",
            priority="low",
            status="todo",
            due_date="2026-12-15",
        ),
    )
    client.post(
        "/api/tasks",
        json=sample_task(
            title="Python project",
            priority="high",
            status="done",
            due_date="2026-12-15",
        ),
    )
    client.post(
        "/api/tasks",
        json=sample_task(
            title="Math assignment",
            description="Study algebra",
            priority="high",
            status="todo",
            due_date="2026-12-15",
        ),
    )
    client.post(
        "/api/tasks",
        json=sample_task(
            title="Python revision",
            priority="high",
            status="todo",
            due_date="2027-01-15",
        ),
    )

    response = client.get(
        "/api/tasks?due_from=2026-12-01"
        "&due_to=2026-12-31"
        "&priority=high"
        "&status=todo"
        "&search=Python"
    )

    assert response.status_code == 200
    assert len(response.json) == 1
    assert response.json[0]["title"] == "Python assignment"


def test_empty_date_filters_return_all_tasks(client):
    client.post(
        "/api/tasks",
        json=sample_task(title="Dated task", due_date="2026-12-15"),
    )
    client.post(
        "/api/tasks",
        json=sample_task(title="Undated task", due_date=None),
    )

    response = client.get("/api/tasks?due_from=&due_to=")

    assert response.status_code == 200
    assert len(response.json) == 2