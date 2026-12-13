"""What has to happen before JHub serves its first request on real data."""

import logging
import time
from collections.abc import Callable
from logging.handlers import RotatingFileHandler
from pathlib import Path

from alembic import command
from alembic.config import Config

from app.core.config import PROJECT_DIR, database_path

ALEMBIC_INI = PROJECT_DIR / "backend" / "alembic.ini"

logger = logging.getLogger("jhub")


def log_to_file(path: Path) -> None:
    """Keep a few small log files. JHub runs hidden, so this is the only trace."""
    path.parent.mkdir(parents=True, exist_ok=True)
    handler = RotatingFileHandler(
        path, maxBytes=1_000_000, backupCount=3, encoding="utf-8"
    )
    handler.setFormatter(
        logging.Formatter("%(asctime)s %(levelname)s [%(name)s] %(message)s")
    )
    logging.basicConfig(level=logging.INFO, handlers=[handler], force=True)


def on_main(project_dir: Path) -> bool:
    try:
        head = (project_dir / ".git" / "HEAD").read_text(encoding="utf-8")
    except OSError:
        return False
    return head.strip() == "ref: refs/heads/main"


def update_database(project_dir: Path = PROJECT_DIR) -> bool:
    """Bring the database up to date, but never with unfinished work.

    An existing database is changed only while the folder is on main. A new
    one holds nothing yet, so it is always created.
    """
    if database_path().exists() and not on_main(project_dir):
        logger.warning("Not on main, so the database was left as it is")
        return False
    config = Config(ALEMBIC_INI, attributes={"configure_logger": False})
    command.upgrade(config, "head")
    return True


def keep_running(
    serve: Callable[[], None],
    tries: int = 3,
    wait: Callable[[float], None] = time.sleep,
) -> None:
    """Start again after a crash, a few times."""
    for attempt in range(1, tries + 1):
        try:
            serve()
            return
        except Exception:
            logger.exception("JHub stopped (try %s of %s)", attempt, tries)
            if attempt == tries:
                raise
            wait(60)
