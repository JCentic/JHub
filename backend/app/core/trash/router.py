from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.core.clock import utc_now
from app.core.db import get_session
from app.core.trash import service
from app.core.trash.schemas import TrashReply

router = APIRouter(prefix="/trash", tags=["trash"])

SessionDep = Annotated[Session, Depends(get_session)]


@router.get("")
def list_trash(request: Request, session: SessionDep) -> list[TrashReply]:
    return service.list_all(session, request.app.state.trash, utc_now())


@router.post(
    "/{module}/{kind}/{item_id}/restore", status_code=status.HTTP_204_NO_CONTENT
)
def restore(
    module: str, kind: str, item_id: int, request: Request, session: SessionDep
) -> None:
    for tool in request.app.state.trash:
        if tool.NAME == module and tool.restore(session, kind, item_id):
            return
    raise HTTPException(status.HTTP_404_NOT_FOUND, "Not in the trash")
