import pytest

from main import create_app


@pytest.fixture
def client(tmp_path):
    return create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.sqlite3")}).test_client()


def test_homepage_has_the_theme_toggle(client):
    page = client.get("/").get_data(as_text=True)

    assert 'id="theme-toggle"' in page


@pytest.mark.parametrize("filename", ["theme.js", "theme.css"])
def test_theme_files_are_linked_and_served(client, filename):
    page = client.get("/").get_data(as_text=True)

    assert f"/static/{filename}" in page
    assert client.get(f"/static/{filename}").status_code == 200
