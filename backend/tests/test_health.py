from types import ModuleType

from fastapi import APIRouter
from fastapi.testclient import TestClient

from app.main import create_app


def test_tool_addresses_start_with_api_v1(tmp_path):
    demo = ModuleType("demo")
    demo.router = APIRouter(prefix="/demo")
    demo.router.add_api_route("/ping", lambda: {"ping": "pong"})
    client = TestClient(create_app(frontend_dist=tmp_path, modules=[demo]))

    response = client.get("/api/v1/demo/ping")

    assert response.json() == {"ping": "pong"}


def test_health_answers_ok(tmp_path):
    client = TestClient(create_app(frontend_dist=tmp_path))

    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_server_runs_without_built_screens(tmp_path):
    client = TestClient(create_app(frontend_dist=tmp_path))

    response = client.get("/")

    assert "not built" in response.json()["message"]


def test_server_serves_built_screens(tmp_path):
    (tmp_path / "index.html").write_text("<h1>JHub</h1>", encoding="utf-8")
    client = TestClient(create_app(frontend_dist=tmp_path))

    response = client.get("/")

    assert response.text == "<h1>JHub</h1>"
