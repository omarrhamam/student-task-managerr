from flask import jsonify


def register_bulk_delete_route(app, get_db):
    @app.delete("/api/tasks/completed")
    def delete_completed_tasks():
        with get_db(app) as db:
            cursor = db.execute(
                "DELETE FROM tasks WHERE status = ?",
                ("done",),
            )

            deleted_count = cursor.rowcount

        return jsonify({"deleted_count": deleted_count}), 200