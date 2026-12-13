"""Task rules. The current time is passed in, so tests can fake it."""

from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.tasks.models import Task
from app.modules.tasks.schemas import TaskCreate, TaskUpdate


class TaskNotFound(Exception):
    pass


class TimeWithoutDate(Exception):
    pass


def list_tasks(session: Session, *, done: bool) -> list[Task]:
    """Open or finished tasks. The ranking rule will replace this order."""
    finished = Task.completed_at.is_not(None)
    query = (
        select(Task)
        .where(Task.deleted_at.is_(None), finished if done else ~finished)
        .order_by(Task.due_date.is_(None), Task.due_date, Task.due_time, Task.id)
    )
    return list(session.scalars(query))


def list_deleted(session: Session) -> list[Task]:
    query = (
        select(Task)
        .where(Task.deleted_at.is_not(None))
        .order_by(Task.deleted_at.desc(), Task.id)
    )
    return list(session.scalars(query))


def get_task(session: Session, task_id: int) -> Task:
    """A task that is not in the trash."""
    task = session.get(Task, task_id)
    if task is None or task.deleted_at is not None:
        raise TaskNotFound
    return task


def create_task(session: Session, data: TaskCreate, now: datetime) -> Task:
    if data.due_time and not data.due_date:
        raise TimeWithoutDate
    task = Task(**data.model_dump(), created_at=now)
    session.add(task)
    session.commit()
    return task


def update_task(session: Session, task_id: int, data: TaskUpdate) -> Task:
    task = get_task(session, task_id)
    changes = data.model_dump(exclude_unset=True)
    # Removing the date also removes the time that belonged to it.
    if "due_date" in changes and changes["due_date"] is None:
        changes.setdefault("due_time", None)

    due_date = changes.get("due_date", task.due_date)
    due_time = changes.get("due_time", task.due_time)
    if due_time and not due_date:
        raise TimeWithoutDate

    for field, value in changes.items():
        setattr(task, field, value)
    session.commit()
    return task


def finish_task(session: Session, task_id: int, now: datetime) -> Task:
    task = get_task(session, task_id)
    if task.completed_at is None:
        task.completed_at = now
        session.commit()
    return task


def reopen_task(session: Session, task_id: int) -> Task:
    task = get_task(session, task_id)
    task.completed_at = None
    session.commit()
    return task


def delete_task(session: Session, task_id: int, now: datetime) -> None:
    """Move to the trash. Nothing is removed yet."""
    task = get_task(session, task_id)
    task.deleted_at = now
    session.commit()


def restore_task(session: Session, task_id: int) -> Task:
    task = session.get(Task, task_id)
    if task is None or task.deleted_at is None:
        raise TaskNotFound
    task.deleted_at = None
    session.commit()
    return task
