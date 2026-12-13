from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy.exc import IntegrityError

from app.core.config import PROJECT_DIR, get_data_dir
from app.core.db import create_db_engine

ALEMBIC_INI = Path(__file__).resolve().parents[1] / "alembic.ini"


def test_development_data_is_the_default():
    assert get_data_dir({}) == PROJECT_DIR / "data"


def test_real_data_needs_to_be_asked_for():
    env = {"JHUB_ENV": "real", "LOCALAPPDATA": "C:/Users/me/AppData/Local"}

    assert get_data_dir(env) == Path("C:/Users/me/AppData/Local/JHub")


def test_data_folder_can_be_set_directly(tmp_path):
    assert get_data_dir({"JHUB_DATA_DIR": str(tmp_path)}) == tmp_path


def test_connection_uses_wal(tmp_path):
    engine = create_db_engine(tmp_path / "test.db")

    with engine.connect() as connection:
        mode = connection.exec_driver_sql("PRAGMA journal_mode").scalar()

    engine.dispose()
    assert mode == "wal"


def test_foreign_keys_are_checked(tmp_path):
    engine = create_db_engine(tmp_path / "test.db")

    with engine.connect() as connection:
        connection.exec_driver_sql("CREATE TABLE parent (id INTEGER PRIMARY KEY)")
        connection.exec_driver_sql(
            "CREATE TABLE child (parent_id INTEGER REFERENCES parent (id))"
        )
        with pytest.raises(IntegrityError):
            connection.exec_driver_sql("INSERT INTO child VALUES (99)")

    engine.dispose()


def test_migrations_run_on_a_new_database(tmp_path, monkeypatch):
    monkeypatch.setenv("JHUB_DATA_DIR", str(tmp_path))

    command.upgrade(Config(str(ALEMBIC_INI)), "head")

    assert (tmp_path / "jhub.db").is_file()


def test_no_migration_is_missing(tmp_path, monkeypatch):
    monkeypatch.setenv("JHUB_DATA_DIR", str(tmp_path))
    config = Config(str(ALEMBIC_INI))
    command.upgrade(config, "head")

    command.check(config)  # fails if a table changed without a migration
