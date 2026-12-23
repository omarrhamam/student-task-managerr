"""Unit tests: validate_task() on its own, without a server or a database."""

import pytest

from main import validate_task


def test_new_task_gets_default_values():
    task, error = validate_task({"title": "Essay"}, partial=False)

    assert error is None
    assert task == {
        "title": "Essay",
        "course": "",
        "description": "",
        "due_date": None,
        "priority": "medium",
        "status": "todo",
    }


def test_spaces_around_text_are_removed():
    task, error = validate_task({"title": "  Essay  ", "course": " English "}, partial=False)

    assert error is None
    assert (task["title"], task["course"]) == ("Essay", "English")


def test_partial_update_returns_only_the_given_field():
    assert validate_task({"status": "done"}, partial=True) == ({"status": "done"}, None)


@pytest.mark.parametrize(
    "payload, field",
    [
        ({"title": "   "}, "title"),
        ({"title": "x" * 121}, "title"),
        ({"title": "Essay", "due_date": "2026-02-30"}, "due_date"),
        ({"title": "Essay", "priority": "urgent"}, "priority"),
        ({"title": "Essay", "owner": "Menna"}, "owner"),
    ],
)
def test_invalid_data_returns_an_error_naming_the_field(payload, field):
    task, error = validate_task(payload, partial=False)

    assert task == {}
    assert field in error
