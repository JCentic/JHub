from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.clock import local_now
from app.core.db import get_session
from app.core.xp import service
from app.core.xp.schemas import XpReply

router = APIRouter(prefix="/xp", tags=["xp"])


@router.get("")
def get_xp(session: Annotated[Session, Depends(get_session)]) -> XpReply:
    return service.status(session, local_now().date())
