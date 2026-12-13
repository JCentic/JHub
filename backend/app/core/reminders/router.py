import logging
from collections.abc import Callable
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.db import get_session
from app.core.reminders import service, toast
from app.core.reminders.schemas import ReminderStatus

router = APIRouter(prefix="/reminders", tags=["reminders"])

logger = logging.getLogger("uvicorn.error")


def get_sender() -> Callable[[str, str], None]:
    return toast.show


@router.get("")
def reminder_status(
    session: Annotated[Session, Depends(get_session)],
) -> ReminderStatus:
    return ReminderStatus(last_run=service.last_run(session))


@router.post("/test", status_code=status.HTTP_204_NO_CONTENT)
def send_test(show: Annotated[Callable, Depends(get_sender)]) -> None:
    try:
        show("JHub", "Notifications are working.")
    except Exception:
        logger.exception("Test notification failed")
        raise HTTPException(
            status.HTTP_503_SERVICE_UNAVAILABLE,
            "Windows couldn't show the notification.",
        ) from None
