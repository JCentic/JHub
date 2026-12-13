"""Work the server does by itself while it runs."""

import asyncio
import logging
from contextlib import asynccontextmanager, suppress

from fastapi import FastAPI

from app.core.reminders import job as reminders
from app.core.trash import job as trash

logger = logging.getLogger("uvicorn.error")


async def _repeat(name: str, work, tools: list, seconds: int) -> None:
    while True:
        try:
            await asyncio.to_thread(work, tools)
        except Exception:
            logger.exception("%s failed", name)
        await asyncio.sleep(seconds)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Short waits, so a computer that was asleep catches up soon.
    jobs = [
        asyncio.create_task(
            _repeat("Emptying old trash", trash.purge_now, app.state.trash, 60 * 60)
        ),
        asyncio.create_task(
            _repeat("Reminders", reminders.check_now, app.state.reminders, 60)
        ),
    ]
    yield
    for job in jobs:
        job.cancel()
        with suppress(asyncio.CancelledError):
            await job
