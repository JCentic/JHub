"""Task addresses. main.py puts them under /api/v1 and requires a token."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.clock import utc_now
from app.core.db import get_session
from app.modules.tasks import service
from app.modules.tasks.schemas import TaskCreate, TaskReply, TaskUpdate

router = APIRouter(prefix="/tasks", tags=["tasks"])

SessionDep = Annotated[Session, Depends(get_session)]

NOT_FOUND = HTTPException(status.HTTP_404_NOT_FOUND, "Task not found")
NEEDS_DATE = HTTPException(
    status.HTTP_422_UNPROCESSABLE_CONTENT, "A due time needs a due date"
)


@router.get("", response_model=list[TaskReply])
def list_tasks(session: SessionDep, done: bool = False):
    return service.list_tasks(session, done=done)


@router.post("", response_model=TaskReply, status_code=status.HTTP_201_CREATED)
def create_task(body: TaskCreate, session: SessionDep):
    try:
        return service.create_task(session, body, utc_now())
    except service.TimeWithoutDate:
        raise NEEDS_DATE from None


# Must come before /{task_id}, or "trash" would be read as an id.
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


@router.post("/{task_id}/finish", response_model=TaskReply)
def finish_task(task_id: int, session: SessionDep):
    try:
        return service.finish_task(session, task_id, utc_now())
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
