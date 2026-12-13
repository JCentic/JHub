import logging

from sqlalchemy.orm import Session

from app.core.clock import utc_now
from app.core.db import get_engine
from app.core.files.service import get_files_dir
from app.core.trash import service

logger = logging.getLogger("uvicorn.error")


def purge_now(tools: list) -> None:
    with Session(get_engine()) as session:
        removed = service.purge(session, get_files_dir(), tools, utc_now())
    # Module and ids only, never what was in them.
    for module, items in removed.items():
        if items:
            logger.info("Trash emptied in %s: %s", module, ", ".join(items))
