from fastapi.testclient import TestClient

from app.main import create_app

BASE_URL = "http://127.0.0.1"


def test_health_answers_ok(tmp_path):
    client = TestClient(create_app(frontend_dist=tmp_path), base_url=BASE_URL)

    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_server_runs_without_built_screens(tmp_path):
    client = TestClient(create_app(frontend_dist=tmp_path), base_url=BASE_URL)

    response = client.get("/")

    assert "not built" in response.json()["message"]


def test_server_serves_built_screens(tmp_path):
    (tmp_path / "index.html").write_text("<h1>JHub</h1>", encoding="utf-8")
    client = TestClient(create_app(frontend_dist=tmp_path), base_url=BASE_URL)

    response = client.get("/")

    assert response.text == "<h1>JHub</h1>"


def test_the_page_is_checked_for_a_newer_version(tmp_path):
    # Without this the desktop window keeps showing old screens after an update.
    (tmp_path / "index.html").write_text("<h1>JHub</h1>", encoding="utf-8")
    client = TestClient(create_app(frontend_dist=tmp_path), base_url=BASE_URL)

    response = client.get("/")

    assert response.headers["cache-control"] == "no-cache"


def test_other_host_names_are_refused(tmp_path):
    client = TestClient(
        create_app(frontend_dist=tmp_path), base_url="http://evil.example"
    )

    response = client.get("/api/health")

    assert response.status_code == 400
