"""Empties old trash while the server runs."""

import asyncio
import logging
from contextlib import asynccontextmanager, suppress

from fastapi import FastAPI
from sqlalchemy.orm import Session

from app.core.clock import utc_now
from app.core.db import get_engine
from app.core.files.service import get_files_dir
from app.core.trash import service

# Checked every hour, so a computer that was asleep catches up soon.
EVERY = 60 * 60

logger = logging.getLogger("uvicorn.error")


def purge_now(tools: list) -> None:
    with Session(get_engine()) as session:
        removed = service.purge(session, get_files_dir(), tools, utc_now())
    # Module and ids only, never what was in them.
    for module, items in removed.items():
        if items:
            logger.info("Trash emptied in %s: %s", module, ", ".join(items))


async def _repeat(tools: list) -> None:
    while True:
        try:
            await asyncio.to_thread(purge_now, tools)
        except Exception:
            logger.exception("Emptying old trash failed")
        await asyncio.sleep(EVERY)


@asynccontextmanager
async def lifespan(app: FastAPI):
    job = asyncio.create_task(_repeat(app.state.trash))
    yield
    job.cancel()
    with suppress(asyncio.CancelledError):
        await job
