"""Shared test tools. Every test gets its own empty database."""

from types import ModuleType

import pytest
from fastapi import APIRouter
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

import app.core.auth.models  # (registers the login tables)
import app.core.files.models  # (registers the file table)
import app.core.reminders.models  # (registers the sent reminders)
import app.core.xp.models  # noqa: F401  (registers the XP table)
from app.core.db import Base, create_db_engine, get_session
from app.core.files.service import get_files_dir
from app.main import create_app
from app.modules import MODULES

BASE_URL = "http://127.0.0.1"


@pytest.fixture
def engine(tmp_path):
    engine = create_db_engine(tmp_path / "test.db")
    Base.metadata.create_all(engine)
    yield engine
    engine.dispose()


@pytest.fixture
def session(engine):
    with Session(engine) as session:
        yield session


@pytest.fixture
def client(engine, tmp_path):
    """A server with every tool and one demo tool, using the test database."""
    demo = ModuleType("demo")
    demo.router = APIRouter(prefix="/demo")
    demo.router.add_api_route("/ping", lambda: {"ping": "pong"})
    app = create_app(frontend_dist=tmp_path, modules=[demo, *MODULES])

    def test_session():
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_session] = test_session
    # Uploads made by tests never reach the real data folder.
    app.dependency_overrides[get_files_dir] = lambda: tmp_path / "files"
    return TestClient(app, base_url=BASE_URL)
