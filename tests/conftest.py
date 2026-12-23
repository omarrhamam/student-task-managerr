import pytest

from main import create_app


@pytest.fixture
def client(tmp_path):
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.sqlite3")})
    return app.test_client()


@pytest.fixture
def add_task(client):
    def add(title="Task", **fields):
        response = client.post("/api/tasks", json={"title": title, **fields})
        assert response.status_code == 201, response.json
        return response.json

    return add
