"""Listing behaviour: ordering, search and filters, plus partial updates."""

import pytest


def titles(response):
    assert response.status_code == 200
    return [task["title"] for task in response.json]


def test_tasks_are_ordered_by_status_then_priority_then_due_date(client, add_task):
    add_task("done", status="done", priority="high")
    add_task("low", priority="low")
    add_task("high, no date", priority="high")
    add_task("high, later", priority="high", due_date="2026-12-30")
    add_task("high, sooner", priority="high", due_date="2026-12-20")
    add_task("in progress", status="in_progress", priority="high")

    assert titles(client.get("/api/tasks")) == [
        "high, sooner",
        "high, later",
        "high, no date",
        "low",
        "in progress",
        "done",
    ]


@pytest.mark.parametrize("term", ["physics", "PHYSICS", "sics"])
def test_search_matches_title_course_and_description(client, add_task, term):
    add_task("Physics sheet")
    add_task("Sheet 2", course="Physics")
    add_task("Sheet 3", description="revise physics notes")
    add_task("Essay")

    found = titles(client.get("/api/tasks", query_string={"search": term}))

    assert sorted(found) == ["Physics sheet", "Sheet 2", "Sheet 3"]


@pytest.mark.parametrize("term, expected", [("100%", "Reach 100%"), ("a_b", "Rename a_b"), ("c\\d", "Path c\\d")])
def test_search_treats_wildcards_as_plain_text(client, add_task, term, expected):
    for title in ("Reach 100%", "Reach 1000", "Rename a_b", "Rename axb", "Path c\\d"):
        add_task(title)

    assert titles(client.get("/api/tasks", query_string={"search": term})) == [expected]


def test_search_is_safe_from_sql_injection(client, add_task):
    add_task("Safe")

    assert titles(client.get("/api/tasks", query_string={"search": "' OR 1=1 --"})) == []
    assert titles(client.get("/api/tasks")) == ["Safe"]


def test_search_and_status_filter_combine(client, add_task):
    add_task("Math open")
    add_task("Math closed", status="done")
    add_task("Art closed", status="done")

    response = client.get("/api/tasks", query_string={"search": "math", "status": "done"})

    assert titles(response) == ["Math closed"]


def test_unknown_status_filter_is_rejected(client):
    assert client.get("/api/tasks?status=late").status_code == 400


def test_partial_update_changes_only_the_given_field(client, add_task):
    task = add_task("Essay", course="English", due_date="2026-12-28", priority="high")

    updated = client.patch(f"/api/tasks/{task['id']}", json={"status": "in_progress"}).json

    assert updated == {**task, "status": "in_progress", "updated_at": updated["updated_at"]}


def test_due_date_can_be_cleared(client, add_task):
    task = add_task("Essay", due_date="2026-12-28")

    updated = client.patch(f"/api/tasks/{task['id']}", json={"due_date": ""}).json

    assert updated["due_date"] is None


def test_delete_removes_only_the_chosen_task(client, add_task):
    first, _ = add_task("First"), add_task("Second")

    client.delete(f"/api/tasks/{first['id']}")

    assert titles(client.get("/api/tasks")) == ["Second"]
