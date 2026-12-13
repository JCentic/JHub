"""Task rules. The current time is passed in, so tests can fake it."""

from datetime import date, datetime
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.files import service as files
from app.core.files.models import StoredFile
from app.core.files.types import document_type
from app.core.settings.service import get_settings, save_settings
from app.core.xp import service as xp
from app.modules.tasks.models import Task
from app.modules.tasks.ranking import Ranked, rank, xp_for
from app.modules.tasks.schemas import (
    RankingSettings,
    RankingSettingsUpdate,
    TaskCreate,
    TaskUpdate,
)

MODULE = "tasks"


class TaskNotFound(Exception):
    pass


class TimeWithoutDate(Exception):
    pass


class AttachmentNotFound(Exception):
    pass


class FileTypeRefused(Exception):
    pass


def list_tasks(session: Session, *, done: bool) -> list[Task]:
    """Open or finished tasks, by due date. Open ones are then ranked."""
    finished = Task.completed_at.is_not(None)
    query = (
        select(Task)
        .where(Task.deleted_at.is_(None), finished if done else ~finished)
        .order_by(Task.due_date.is_(None), Task.due_date, Task.due_time, Task.id)
    )
    return list(session.scalars(query))


def list_ranked(session: Session, now: datetime) -> list[Ranked]:
    """Open tasks, the one to do next first. `now` is local time."""
    open_tasks = list_tasks(session, done=False)
    return rank(open_tasks, load_settings(session), now)


def load_settings(session: Session) -> RankingSettings:
    return RankingSettings(**get_settings(session, MODULE))


def change_settings(session: Session, data: RankingSettingsUpdate) -> RankingSettings:
    save_settings(session, MODULE, data.model_dump(exclude_unset=True))
    return load_settings(session)


def pin_task(session: Session, task_id: int, position: int | None) -> Task:
    """Put a task at `position` among the pinned tasks shown in the list."""
    task = get_task(session, task_id)
    # Finished and trashed tasks keep their pin, so they are kept in the order.
    others = [t for t in _pinned(session) if t.id != task.id]
    shown = [t for t in others if t.completed_at is None and t.deleted_at is None]
    if position is not None and position < len(shown):
        others.insert(others.index(shown[position]), task)
    else:
        others.append(task)
    _number(others)
    session.commit()
    return task


def unpin_task(session: Session, task_id: int) -> Task:
    task = get_task(session, task_id)
    task.pinned_position = None
    _number([t for t in _pinned(session) if t.id != task.id])
    session.commit()
    return task


def _pinned(session: Session) -> list[Task]:
    query = (
        select(Task)
        .where(Task.pinned_position.is_not(None))
        .order_by(Task.pinned_position, Task.id)
    )
    return list(session.scalars(query))


def _number(tasks: list[Task]) -> None:
    for position, task in enumerate(tasks):
        task.pinned_position = position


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


def finish_task(session: Session, task_id: int, now: datetime, today: date) -> Task:
    """`now` is UTC. `today` is the local date, for the daily XP limit."""
    task = get_task(session, task_id)
    if task.completed_at is None:
        task.completed_at = now
        worth = xp_for(task, load_settings(session))
        xp.give(session, MODULE, task.id, worth, today)
        session.commit()
    return task


def reopen_task(session: Session, task_id: int) -> Task:
    task = get_task(session, task_id)
    if task.completed_at is not None:
        task.completed_at = None
        xp.take_back(session, MODULE, task.id)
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


def list_attachments(session: Session, task_id: int) -> list[StoredFile]:
    return files.list_for(session, MODULE, get_task(session, task_id).id)


def add_attachment(
    session: Session,
    folder: Path,
    task_id: int,
    name: str,
    data: bytes,
    now: datetime,
) -> StoredFile:
    task = get_task(session, task_id)
    # Checked first: a file cut off at the limit would look like a broken one.
    if len(data) > files.MAX_BYTES:
        raise files.FileTooLarge
    kind = document_type(name, data)
    if kind is None:
        raise FileTypeRefused
    content_type, suffix = kind
    return files.add(
        session,
        folder,
        MODULE,
        task.id,
        data=data,
        original_name=name,
        content_type=content_type,
        suffix=suffix,
        now=now,
    )


def get_attachment(
    session: Session, task_id: int, file_id: int, *, deleted: bool = False
) -> StoredFile:
    task = get_task(session, task_id)
    row = files.get(session, MODULE, task.id, file_id, deleted=deleted)
    if row is None:
        raise AttachmentNotFound
    return row


def remove_attachment(
    session: Session, task_id: int, file_id: int, now: datetime
) -> None:
    """Move to the trash. The file stays on disk."""
    get_attachment(session, task_id, file_id).deleted_at = now
    session.commit()


def restore_attachment(session: Session, task_id: int, file_id: int) -> StoredFile:
    row = get_attachment(session, task_id, file_id, deleted=True)
    row.deleted_at = None
    session.commit()
    return row
