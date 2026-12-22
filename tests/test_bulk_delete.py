import pytest

from main import create_app


@pytest.fixture
def client(tmp_path):
    app = create_app({
        "TESTING": True,
        "DATABASE": str(tmp_path / "bulk-delete.sqlite3"),
    })

    return app.test_client()


def create_task(client, title, status):
    response = client.post(
        "/api/tasks",
        json={
            "title": title,
            "status": status,
            "priority": "medium",
        },
    )

    assert response.status_code == 201

    return response.json


def test_bulk_delete_only_removes_completed_tasks(client):
    create_task(client, "Completed task 1", "done")
    create_task(client, "Completed task 2", "done")
    create_task(client, "Unfinished task", "todo")
    create_task(client, "Ongoing task", "in_progress")

    response = client.delete("/api/tasks/completed")

    assert response.status_code == 200
    assert response.json == {"deleted_count": 2}

    remaining = client.get("/api/tasks").json

    assert {task["title"] for task in remaining} == {
        "Unfinished task",
        "Ongoing task",
    }


def test_bulk_delete_when_no_tasks_are_completed(client):
    create_task(client, "Unfinished task", "todo")

    response = client.delete("/api/tasks/completed")

    assert response.status_code == 200
    assert response.json == {"deleted_count": 0}
    assert len(client.get("/api/tasks").json) == 1


def test_bulk_delete_all_completed_tasks(client):
    create_task(client, "Math", "done")
    create_task(client, "Physics", "done")

    response = client.delete("/api/tasks/completed")

    assert response.status_code == 200
    assert response.json == {"deleted_count": 2}
    assert client.get("/api/tasks").json == []


def test_bulk_delete_again_returns_zero(client):
    create_task(client, "Completed task", "done")

    first = client.delete("/api/tasks/completed")
    second = client.delete("/api/tasks/completed")

    assert first.json == {"deleted_count": 1}
    assert second.status_code == 200
    assert second.json == {"deleted_count": 0}