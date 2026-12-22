from datetime import datetime, timezone

from flask import jsonify


def register_duplicate_route(app, get_db, api_error):
    @app.post("/api/tasks/<int:task_id>/duplicate")
    def duplicate_task(task_id):
        now = datetime.now(timezone.utc).isoformat(timespec="seconds")

        with get_db(app) as db:
            cursor = db.execute(
                """INSERT INTO tasks
                   (title, course, due_date, priority, status,
                    description, created_at, updated_at)
                   SELECT title, course, due_date, priority, 'todo',
                          description, ?, ?
                   FROM tasks
                   WHERE id = ?""",
                (now, now, task_id),
            )

            if cursor.rowcount == 0:
                return api_error("Task not found", 404)

            duplicated = db.execute(
                "SELECT * FROM tasks WHERE id = ?",
                (cursor.lastrowid,),
            ).fetchone()

        return jsonify(dict(duplicated)), 201