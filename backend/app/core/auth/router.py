from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.auth import service
from app.core.auth.dependencies import require_login
from app.core.auth.schemas import NewPin, Pin, PinChange, Status, TokenReply
from app.core.db import get_session

router = APIRouter(prefix="/auth", tags=["auth"])

SessionDep = Annotated[Session, Depends(get_session)]


def _locked(locked: service.Locked, now: datetime) -> HTTPException:
    seconds = int((locked.until - now).total_seconds()) + 1
    return HTTPException(
        status.HTTP_429_TOO_MANY_REQUESTS,
        "Too many wrong tries. Wait, then try again.",
        headers={"Retry-After": str(seconds)},
    )


@router.get("/status")
def get_status(session: SessionDep) -> Status:
    return Status(set_up=service.is_set_up(session))


@router.post("/setup", status_code=status.HTTP_201_CREATED)
def set_up(body: NewPin, session: SessionDep) -> TokenReply:
    try:
        token = service.set_up(session, body.pin, service.utc_now())
    except service.AlreadySetUp:
        raise HTTPException(status.HTTP_409_CONFLICT, "A PIN is already set") from None
    return TokenReply(token=token)


@router.post("/login")
def login(body: Pin, session: SessionDep) -> TokenReply:
    now = service.utc_now()
    try:
        token = service.login(session, body.pin, now)
    except service.NotSetUp:
        raise HTTPException(status.HTTP_409_CONFLICT, "No PIN is set yet") from None
    except service.WrongPin:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Wrong PIN") from None
    except service.Locked as locked:
        raise _locked(locked, now) from None
    return TokenReply(token=token)


@router.post("/change-pin", status_code=status.HTTP_204_NO_CONTENT)
def change_pin(
    body: PinChange,
    token: Annotated[str, Depends(require_login)],
    session: SessionDep,
) -> None:
    now = service.utc_now()
    try:
        service.change_pin(session, body.current_pin, body.new_pin, token, now)
    except service.WrongPin:
        # Not 401: the request is signed in, so the screen must not sign out.
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Wrong current PIN") from None
    except service.Locked as locked:
        raise _locked(locked, now) from None


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(token: Annotated[str, Depends(require_login)], session: SessionDep) -> None:
    service.logout(session, token)
