"""Task addresses. main.py puts them under /api/v1 and requires a token."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.clock import local_now, utc_now
from app.core.db import get_session
from app.modules.tasks import service
from app.modules.tasks.schemas import (
    PinRequest,
    RankedTaskReply,
    RankingSettings,
    RankingSettingsUpdate,
    TaskCreate,
    TaskReply,
    TaskUpdate,
)

router = APIRouter(prefix="/tasks", tags=["tasks"])

SessionDep = Annotated[Session, Depends(get_session)]

NOT_FOUND = HTTPException(status.HTTP_404_NOT_FOUND, "Task not found")
NEEDS_DATE = HTTPException(
    status.HTTP_422_UNPROCESSABLE_CONTENT, "A due time needs a due date"
)


@router.get("", response_model=list[RankedTaskReply])
def list_tasks(session: SessionDep, done: bool = False):
    if done:
        return service.list_tasks(session, done=True)
    return [
        RankedTaskReply(
            **TaskReply.model_validate(item.task).model_dump(),
            group=item.group,
            why=item.why,
            score=item.score,
            warning=item.warning,
            xp=item.xp,
        )
        for item in service.list_ranked(session, local_now())
    ]


@router.post("", response_model=TaskReply, status_code=status.HTTP_201_CREATED)
def create_task(body: TaskCreate, session: SessionDep):
    try:
        return service.create_task(session, body, utc_now())
    except service.TimeWithoutDate:
        raise NEEDS_DATE from None


# Fixed words must come before /{task_id}, or they would be read as an id.
@router.get("/settings")
def get_settings(session: SessionDep) -> RankingSettings:
    return service.load_settings(session)


@router.patch("/settings")
def change_settings(
    body: RankingSettingsUpdate, session: SessionDep
) -> RankingSettings:
    return service.change_settings(session, body)


@router.get("/trash", response_model=list[TaskReply])
def list_deleted(session: SessionDep):
    return service.list_deleted(session)


@router.get("/{task_id}", response_model=TaskReply)
def get_task(task_id: int, session: SessionDep):
    try:
        return service.get_task(session, task_id)
    except service.TaskNotFound:
        raise NOT_FOUND from None


@router.patch("/{task_id}", response_model=TaskReply)
def update_task(task_id: int, body: TaskUpdate, session: SessionDep):
    try:
        return service.update_task(session, task_id, body)
    except service.TaskNotFound:
        raise NOT_FOUND from None
    except service.TimeWithoutDate:
        raise NEEDS_DATE from None


@router.put("/{task_id}/pin", response_model=TaskReply)
def pin_task(task_id: int, body: PinRequest, session: SessionDep):
    try:
        return service.pin_task(session, task_id, body.position)
    except service.TaskNotFound:
        raise NOT_FOUND from None


@router.delete("/{task_id}/pin", response_model=TaskReply)
def unpin_task(task_id: int, session: SessionDep):
    try:
        return service.unpin_task(session, task_id)
    except service.TaskNotFound:
        raise NOT_FOUND from None


@router.post("/{task_id}/finish", response_model=TaskReply)
def finish_task(task_id: int, session: SessionDep):
    try:
        return service.finish_task(session, task_id, utc_now(), local_now().date())
    except service.TaskNotFound:
        raise NOT_FOUND from None


@router.post("/{task_id}/reopen", response_model=TaskReply)
def reopen_task(task_id: int, session: SessionDep):
    try:
        return service.reopen_task(session, task_id)
    except service.TaskNotFound:
        raise NOT_FOUND from None


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int, session: SessionDep) -> None:
    try:
        service.delete_task(session, task_id, utc_now())
    except service.TaskNotFound:
        raise NOT_FOUND from None


@router.post("/{task_id}/restore", response_model=TaskReply)
def restore_task(task_id: int, session: SessionDep):
    try:
        return service.restore_task(session, task_id)
    except service.TaskNotFound:
        raise NOT_FOUND from None
