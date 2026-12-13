"""The SQLite connection shared by every tool."""

from collections.abc import Iterator
from functools import lru_cache
from pathlib import Path

from sqlalchemy import URL, Engine, MetaData, create_engine, event
from sqlalchemy.orm import DeclarativeBase, Session

from app.core.config import database_path

# Gives every constraint a name, so a later migration can change or drop it.
NAMING_CONVENTION = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    """Every table in every tool is built on this."""

    metadata = MetaData(naming_convention=NAMING_CONVENTION)


def create_db_engine(path: Path, *, foreign_keys: bool = True) -> Engine:
    path.parent.mkdir(parents=True, exist_ok=True)
    # Errors reach the log without the text of tasks in them.
    engine = create_engine(
        URL.create("sqlite", database=str(path)), hide_parameters=True
    )

    @event.listens_for(engine, "connect")
    def set_sqlite_pragmas(dbapi_connection, connection_record):
        # SQLite ignores these inside a transaction, so switch to autocommit.
        previous = dbapi_connection.autocommit
        dbapi_connection.autocommit = True
        cursor = dbapi_connection.cursor()
        cursor.execute(f"PRAGMA foreign_keys={'ON' if foreign_keys else 'OFF'}")
        cursor.execute("PRAGMA journal_mode=WAL")
        cursor.close()
        dbapi_connection.autocommit = previous

    return engine


@lru_cache
def get_engine() -> Engine:
    return create_db_engine(database_path())


def get_session() -> Iterator[Session]:
    """One session per request. The service commits its own changes."""
    with Session(get_engine()) as session:
        yield session
