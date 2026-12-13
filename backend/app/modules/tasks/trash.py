"""What the to-do tool puts in the shared trash: tasks and their files."""

from datetime import datetime
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.files import service as files
from app.core.trash.schemas import TrashItem
from app.modules.tasks import service
from app.modules.tasks.models import Task

NAME = service.MODULE


def list_items(session: Session) -> list[TrashItem]:
    items = [
        TrashItem(
            kind="task",
            id=task.id,
            title=task.title,
            detail="Task",
            deleted_at=task.deleted_at,
        )
        for task in service.list_deleted(session)
    ]
    for row in files.trashed(session, NAME):
        task = session.get(Task, row.item_id)
        # A removed task takes its files with it, so they are not listed alone.
        if task and task.deleted_at is None:
            items.append(
                TrashItem(
                    kind="file",
                    id=row.id,
                    title=row.original_name,
                    detail=f"File from “{task.title}”",
                    deleted_at=row.deleted_at,
                )
            )
    return items


def restore(session: Session, kind: str, item_id: int) -> bool:
    try:
        if kind == "task":
            service.restore_task(session, item_id)
            return True
        if kind == "file":
            row = next(
                (f for f in files.trashed(session, NAME) if f.id == item_id), None
            )
            if row:
                service.restore_attachment(session, row.item_id, row.id)
                return True
    except (service.TaskNotFound, service.AttachmentNotFound):
        pass
    return False


def purge(session: Session, folder: Path, before: datetime) -> list[str]:
    """Remove for good what was deleted before `before`. XP stays."""
    removed, names = [], []
    for row in files.trashed(session, NAME):
        if row.deleted_at < before:
            names.append(row.stored_name)
            removed.append(f"file {row.id}")
            session.delete(row)
    session.flush()

    old_tasks = select(Task).where(Task.deleted_at < before)
    for task in session.scalars(old_tasks):
        # A new task may get this id, so no file may be left pointing at it.
        for row in files.every_file(session, NAME, task.id):
            names.append(row.stored_name)
            session.delete(row)
        removed.append(f"task {task.id}")
        session.delete(task)

    session.commit()
    files.unlink(folder, names)
    return removed
