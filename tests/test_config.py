from main import create_app


def test_database_path_comes_from_environment(tmp_path, monkeypatch):
    database = tmp_path / "data" / "live.sqlite3"
    monkeypatch.setenv("DATABASE", str(database))

    app = create_app()

    assert app.config["DATABASE"] == str(database)
    assert database.exists()


def test_tasks_survive_an_app_restart(tmp_path):
    config = {"TESTING": True, "DATABASE": str(tmp_path / "tasks.sqlite3")}
    create_app(config).test_client().post("/api/tasks", json={"title": "Keep me"})

    tasks = create_app(config).test_client().get("/api/tasks").json

    assert [task["title"] for task in tasks] == ["Keep me"]
