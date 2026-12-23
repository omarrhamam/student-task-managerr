from __future__ import annotations

import os
import sqlite3
from contextlib import contextmanager
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any, Iterator

from flask import Flask, jsonify, render_template, request


STATUSES = {"todo", "in_progress", "done"}
PRIORITIES = {"low", "medium", "high"}
TASK_FIELDS = {"title", "course", "due_date", "priority", "status", "description"}


def create_app(test_config: dict[str, Any] | None = None) -> Flask:
    app = Flask(__name__)
    # On the live server DATABASE points to storage that survives a redeploy.
    app.config.from_mapping(
        DATABASE=os.environ.get("DATABASE")
        or str(Path(app.instance_path) / "student_tasks.sqlite3"),
    )
    if test_config:
        app.config.update(test_config)
    Path(app.config["DATABASE"]).parent.mkdir(parents=True, exist_ok=True)
    initialize_database(app)

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/api/health")
    def health():
        return jsonify({"status": "ok"})

    @app.get("/api/tasks")
    def list_tasks():
        status = request.args.get("status", "").strip()
        priority = request.args.get("priority", "").strip()
        search = request.args.get("search", "").strip()

        # NEW FEATURE: Due-date range filtering
        due_from = request.args.get("due_from", "").strip()
        due_to = request.args.get("due_to", "").strip()

        if status and status not in STATUSES:
            return api_error("status must be todo, in_progress, or done", 400)

        if priority and priority not in PRIORITIES:
            return api_error("priority must be low, medium, or high", 400)

        # Validate date filters
        for field, value in (("due_from", due_from), ("due_to", due_to)):
            if value:
                try:
                    parsed_date = date.fromisoformat(value)
                except ValueError:
                    return api_error(
                        f"{field} must be a valid ISO date (YYYY-MM-DD)", 400
                    )

                if parsed_date.isoformat() != value:
                    return api_error(
                        f"{field} must be a valid ISO date (YYYY-MM-DD)", 400
                    )

        if due_from and due_to and due_from > due_to:
            return api_error(
                "Start date must not be after end date", 400
            )

        query = "SELECT * FROM tasks"
        conditions: list[str] = []
        values: list[str] = []

        if status:
            conditions.append("status = ?")
            values.append(status)

        if priority:
            conditions.append("priority = ?")
            values.append(priority)

        # Apply due-date filters
        if due_from:
            conditions.append("due_date >= ?")
            values.append(due_from)

        if due_to:
            conditions.append("due_date <= ?")
            values.append(due_to)

        if search:
            conditions.append(
                "(title LIKE ? ESCAPE '\\' OR course LIKE ? ESCAPE '\\' "
                "OR description LIKE ? ESCAPE '\\')"
            )
            escaped_search = search.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
            pattern = f"%{escaped_search}%"
            values.extend((pattern, pattern, pattern))

        if conditions:
            query += " WHERE " + " AND ".join(conditions)

        query += " ORDER BY CASE status WHEN 'todo' THEN 0 WHEN 'in_progress' THEN 1 ELSE 2 END, "
        query += "CASE priority WHEN 'high' THEN 0 WHEN 'medium' THEN 1 ELSE 2 END, "
        query += "CASE WHEN due_date IS NULL THEN 1 ELSE 0 END, due_date, id DESC"

        with get_db(app) as db:
            tasks = [dict(row) for row in db.execute(query, values).fetchall()]

        return jsonify(tasks)

    @app.post("/api/tasks")
    def create_task():
        payload = request.get_json(silent=True)

        if not isinstance(payload, dict):
            return api_error("Request body must be a JSON object", 400)

        task, error = validate_task(payload, partial=False)

        if error:
            return api_error(error, 400)

        now = datetime.now(timezone.utc).isoformat(timespec="seconds")

        with get_db(app) as db:
            cursor = db.execute(
                """INSERT INTO tasks
                   (title, course, due_date, priority, status, description, created_at, updated_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    task["title"],
                    task["course"],
                    task["due_date"],
                    task["priority"],
                    task["status"],
                    task["description"],
                    now,
                    now,
                ),
            )

            created = db.execute(
                "SELECT * FROM tasks WHERE id = ?",
                (cursor.lastrowid,),
            ).fetchone()

        return jsonify(dict(created)), 201

    @app.patch("/api/tasks/<int:task_id>")
    def update_task(task_id: int):
        payload = request.get_json(silent=True)

        if not isinstance(payload, dict):
            return api_error("Request body must be a JSON object", 400)

        if not payload:
            return api_error("Provide at least one field to update", 400)

        task, error = validate_task(payload, partial=True)

        if error:
            return api_error(error, 400)

        with get_db(app) as db:
            existing = db.execute(
                "SELECT * FROM tasks WHERE id = ?",
                (task_id,),
            ).fetchone()

            if existing is None:
                return api_error("Task not found", 404)

            updated = dict(existing)
            updated.update(task)

            updated["updated_at"] = datetime.now(
                timezone.utc
            ).isoformat(timespec="seconds")

            db.execute(
                """UPDATE tasks
                   SET title = ?, course = ?, due_date = ?, priority = ?, status = ?,
                       description = ?, updated_at = ?
                   WHERE id = ?""",
                (
                    updated["title"],
                    updated["course"],
                    updated["due_date"],
                    updated["priority"],
                    updated["status"],
                    updated["description"],
                    updated["updated_at"],
                    task_id,
                ),
            )

        return jsonify(updated)

    @app.delete("/api/tasks/<int:task_id>")
    def delete_task(task_id: int):
        with get_db(app) as db:
            cursor = db.execute(
                "DELETE FROM tasks WHERE id = ?",
                (task_id,),
            )

        if cursor.rowcount == 0:
            return api_error("Task not found", 404)

        return "", 204

    from task_duplication import register_duplicate_route
    register_duplicate_route(app, get_db, api_error)

    from bulk_delete import register_bulk_delete_route
    register_bulk_delete_route(app, get_db)

    return app


@contextmanager
def get_db(app: Flask) -> Iterator[sqlite3.Connection]:
    db = sqlite3.connect(app.config["DATABASE"])
    db.row_factory = sqlite3.Row

    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def initialize_database(app: Flask) -> None:
    with get_db(app) as db:
        db.execute(
            """CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                course TEXT NOT NULL DEFAULT '',
                due_date TEXT,
                priority TEXT NOT NULL,
                status TEXT NOT NULL,
                description TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )"""
        )


def validate_task(
    payload: dict[str, Any], partial: bool
) -> tuple[dict[str, Any], str | None]:

    unknown = set(payload) - TASK_FIELDS

    if unknown:
        return {}, f"Unknown field(s): {', '.join(sorted(unknown))}"

    result: dict[str, Any] = {}

    if not partial or "title" in payload:
        title = payload.get("title")

        if not isinstance(title, str) or not title.strip():
            return {}, "title is required and must not be empty"

        if len(title.strip()) > 120:
            return {}, "title must be 120 characters or fewer"

        result["title"] = title.strip()

    for field, limit in (("course", 80), ("description", 2000)):
        if field in payload or not partial:
            value = payload.get(field, "")

            if not isinstance(value, str):
                return {}, f"{field} must be a string"

            if len(value.strip()) > limit:
                return {}, f"{field} must be {limit} characters or fewer"

            result[field] = value.strip()

    if "due_date" in payload or not partial:
        due_date = payload.get("due_date") or None

        if due_date is not None:
            if not isinstance(due_date, str):
                return {}, "due_date must be an ISO date (YYYY-MM-DD) or empty"

            try:
                parsed_date = date.fromisoformat(due_date)
            except ValueError:
                return {}, "due_date must be a valid ISO date (YYYY-MM-DD)"

            if parsed_date.isoformat() != due_date:
                return {}, "due_date must be a valid ISO date (YYYY-MM-DD)"

        result["due_date"] = due_date

    if "priority" in payload or not partial:
        priority = payload.get("priority", "medium")

        if not isinstance(priority, str) or priority not in PRIORITIES:
            return {}, "priority must be low, medium, or high"

        result["priority"] = priority

    if "status" in payload or not partial:
        status = payload.get("status", "todo")

        if not isinstance(status, str) or status not in STATUSES:
            return {}, "status must be todo, in_progress, or done"

        result["status"] = status

    return result, None


def api_error(message: str, status_code: int):
    return jsonify({"error": message}), status_code


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)