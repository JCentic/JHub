from types import ModuleType

import pytest
from fastapi import APIRouter, HTTPException
from fastapi.testclient import TestClient
from sqlalchemy import text

from app.core.auth.dependencies import require_login
from app.main import create_app

BASE_URL = "http://127.0.0.1"
TYPED = "Buy a present"
URL = "/api/v1/demo"


@pytest.fixture
def api(session, tmp_path):
    """A server with one tool whose addresses fail in different ways."""

    def broken():
        raise ValueError(TYPED)

    def broken_query():
        session.execute(text("SELECT :title FROM no_such_table"), {"title": TYPED})

    def missing():
        raise HTTPException(404, detail="Not found")

    demo = ModuleType("demo")
    demo.router = APIRouter(prefix="/demo")
    demo.router.add_api_route("/broken", broken)
    demo.router.add_api_route("/broken-query", broken_query)
    demo.router.add_api_route("/missing", missing)
    app = create_app(frontend_dist=tmp_path, modules=[demo])
    app.dependency_overrides[require_login] = lambda: "token"
    return TestClient(app, base_url=BASE_URL)


def test_an_unexpected_error_shows_an_id_that_is_in_the_log(api, caplog):
    response = api.get(f"{URL}/broken")

    assert response.status_code == 500
    error_id = response.json()["error_id"]
    assert error_id in response.json()["detail"]
    assert f"Error {error_id} on GET {URL}/broken: ValueError" in caplog.text


def test_what_was_typed_is_not_logged_or_shown(api, caplog):
    response = api.get(f"{URL}/broken")

    assert TYPED not in caplog.text
    assert TYPED not in response.text


def test_a_database_error_says_why_without_its_values(api, caplog):
    api.get(f"{URL}/broken-query")

    assert "no such table" in caplog.text
    assert TYPED not in caplog.text


def test_every_error_gets_its_own_id(api):
    first = api.get(f"{URL}/broken").json()["error_id"]
    second = api.get(f"{URL}/broken").json()["error_id"]

    assert first != second


def test_an_expected_error_has_no_id(api):
    response = api.get(f"{URL}/missing")

    assert response.status_code == 404
    assert response.json() == {"detail": "Not found"}
