import pytest
from fastapi.testclient import TestClient
from sqlalchemy import inspect

from app.core import startup
from app.core.auth import service
from app.core.db import create_db_engine
from app.main import create_app

BASE_URL = "http://127.0.0.1"


def project(tmp_path, branch):
    (tmp_path / ".git").mkdir()
    head = f"ref: refs/heads/{branch}\n"
    (tmp_path / ".git" / "HEAD").write_text(head, encoding="utf-8")
    return tmp_path


def tables(path):
    engine = create_db_engine(path)
    names = inspect(engine).get_table_names()
    engine.dispose()
    return names


def test_only_main_counts_as_main(tmp_path):
    assert startup.on_main(project(tmp_path, "main"))
    assert not startup.on_main(tmp_path / "somewhere-else")


def test_a_new_database_is_created_on_any_branch(tmp_path, monkeypatch):
    monkeypatch.setenv("JHUB_DATA_DIR", str(tmp_path / "data"))

    updated = startup.update_database(project(tmp_path, "feat/half-done"))

    assert updated
    assert "auth_account" in tables(tmp_path / "data" / "jhub.db")


def test_an_existing_database_is_left_alone_off_main(tmp_path, monkeypatch):
    monkeypatch.setenv("JHUB_DATA_DIR", str(tmp_path / "data"))
    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "jhub.db").touch()

    updated = startup.update_database(project(tmp_path, "feat/half-done"))

    assert not updated
    assert tables(tmp_path / "data" / "jhub.db") == []


def test_it_starts_again_after_a_crash():
    starts = []

    def serve():
        starts.append(1)
        if len(starts) < 2:
            raise RuntimeError("boom")

    startup.keep_running(serve, wait=lambda seconds: None)

    assert len(starts) == 2


def test_it_gives_up_after_a_few_crashes():
    def serve():
        raise RuntimeError("boom")

    with pytest.raises(RuntimeError):
        startup.keep_running(serve, wait=lambda seconds: None)


def test_daily_use_hides_the_api_pages(tmp_path):
    app = create_app(frontend_dist=tmp_path, docs=False)

    response = TestClient(app, base_url=BASE_URL).get("/openapi.json")

    assert response.status_code == 404


def test_a_reset_pin_replaces_the_old_one_and_signs_out(session):
    now = service.utc_now()
    token = service.set_up(session, "482913", now)

    service.reset_pin(session, "135790")

    assert not service.is_valid_token(session, token, now)
    assert service.login(session, "135790", now)
