import logging

from sqlalchemy.orm import Session

from app.core.clock import local_now
from app.core.db import get_engine
from app.core.reminders import service, toast

logger = logging.getLogger("uvicorn.error")


def check_now(tools: list) -> None:
    with Session(get_engine()) as session:
        sent = service.send_due(session, tools, local_now(), toast.show)
    # Ids only, never titles.
    if sent:
        logger.info("Reminders sent: %s", ", ".join(sent))
