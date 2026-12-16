"""When the to-do tool wants to remind about a task."""

from datetime import datetime, time, timedelta

from sqlalchemy.orm import Session

from app.core.reminders.schemas import Reminder
from app.modules.tasks import service

NAME = service.MODULE
# How long before the due time each reminder comes.
BEFORE = {
    "day": timedelta(days=1),
    "hours": timedelta(hours=3),
    "soon": timedelta(minutes=30),
}
# A task with a date but no time counts as due then.
NO_TIME = time(18)


def between(session: Session, start: datetime, end: datetime) -> list[Reminder]:
    """Reminders for open tasks with `start` < time <= `end`, in local time."""
    found = []
    for task in service.list_tasks(session, done=False):
        if task.due_date is None:
            continue
        due = datetime.combine(task.due_date, task.due_time or NO_TIME)
        for kind, before in BEFORE.items():
            at = due - before
            if start < at <= end:
                found.append(
                    Reminder(
                        # A new due time gives a new id, so it reminds again.
                        id=f"{task.id}:{kind}:{due:%Y-%m-%dT%H:%M}",
                        item_id=task.id,
                        title=task.title,
                        message=_message(due),
                        at=at,
                    )
                )
    return found


def _message(due: datetime) -> str:
    minutes = f":{due.minute:02}" if due.minute else ""
    clock = f"{due.hour % 12 or 12}{minutes} {'AM' if due.hour < 12 else 'PM'}"
    return f"Due {due:%A, %B} {due.day} at {clock}"
