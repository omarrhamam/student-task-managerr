"""Input rules: what the API accepts, trims, fills in and rejects."""

import pytest


def test_only_title_is_required_and_defaults_are_applied(add_task):
    task = add_task("Read chapter 3")

    assert task["priority"] == "medium"
    assert task["status"] == "todo"
    assert task["course"] == ""
    assert task["description"] == ""
    assert task["due_date"] is None


def test_text_fields_are_trimmed(add_task):
    task = add_task("  Lab report  ", course="  Biology ", description=" draft ")

    assert (task["title"], task["course"], task["description"]) == ("Lab report", "Biology", "draft")


@pytest.mark.parametrize("field, limit", [("title", 120), ("course", 80), ("description", 2000)])
def test_text_length_limits(client, field, limit):
    accepted = client.post("/api/tasks", json={"title": "T", field: "x" * limit})
    rejected = client.post("/api/tasks", json={"title": "T", field: "x" * (limit + 1)})

    assert accepted.status_code == 201
    assert rejected.status_code == 400
    assert field in rejected.json["error"]


@pytest.mark.parametrize(
    "field, value",
    [
        ("title", None),
        ("title", 5),
        ("course", 5),
        ("description", ["a"]),
        ("due_date", 20261231),
        ("due_date", "31-12-2026"),
        ("due_date", "20261231"),
        ("priority", None),
        ("status", "finished"),
        ("status", 1),
    ],
)
def test_wrong_types_and_values_are_rejected(client, field, value):
    response = client.post("/api/tasks", json={"title": "T", field: value})

    assert response.status_code == 400
    assert field in response.json["error"]
    assert client.get("/api/tasks").json == []


@pytest.mark.parametrize("method, url", [("post", "/api/tasks"), ("patch", "/api/tasks/1")])
@pytest.mark.parametrize("body", ["not json", "[]"])
def test_body_must_be_a_json_object(client, method, url, body):
    response = getattr(client, method)(url, data=body, content_type="application/json")

    assert response.status_code == 400
    assert response.json["error"] == "Request body must be a JSON object"


def test_invalid_update_leaves_the_task_unchanged(client, add_task):
    task = add_task("Original")

    response = client.patch(f"/api/tasks/{task['id']}", json={"title": "New", "priority": "urgent"})

    assert response.status_code == 400
    assert client.get("/api/tasks").json == [task]
