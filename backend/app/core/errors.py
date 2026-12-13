"""Gives an unexpected error an ID, shown on screen and written in the log."""

import logging
import secrets
import traceback

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError

logger = logging.getLogger("uvicorn.error")


def add_error_ids(app: FastAPI) -> None:
    @app.middleware("http")
    async def catch_unexpected(request: Request, call_next):
        try:
            return await call_next(request)
        # Catching everything is the point: any surprise needs an ID.
        except Exception as error:  # noqa: BLE001
            error_id = secrets.token_hex(4)
            # An error's own text can hold what was typed, so only its name is
            # logged. Database errors are safe: db.py hides their values.
            what = type(error).__name__
            if isinstance(error, SQLAlchemyError):
                what = str(error)
            logger.error(
                "Error %s on %s %s: %s\n%s",
                error_id,
                request.method,
                request.url.path,
                what,
                "".join(traceback.format_tb(error.__traceback__)),
            )
            message = (
                "Something went wrong in JHub. Try again. "
                f"If it keeps happening, look for {error_id} in jhub.log."
            )
            return JSONResponse(
                status_code=500,
                content={"detail": message, "error_id": error_id},
            )
