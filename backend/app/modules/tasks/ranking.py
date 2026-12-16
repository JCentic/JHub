"""The ranking rule (docs/ranking-rule-plan.md).

It never touches the database: tasks and the current local time go in, and the
ordered list comes out. Every task is treated as taking the same time, so the due
date decides the order.
"""

from dataclasses import dataclass
from datetime import datetime, time
from enum import StrEnum

from app.modules.tasks.models import Task
from app.modules.tasks.schemas import Difficulty

XP = {Difficulty.EASY: 20, Difficulty.MEDIUM: 25, Difficulty.HARD: 30}


class Group(StrEnum):
    """In the order they appear, top to bottom."""

    PINNED = "pinned"
    OVERDUE = "overdue"
    DUE_TODAY = "due_today"
    UPCOMING = "upcoming"
    NO_DUE_DATE = "no_due_date"


@dataclass
class Ranked:
    task: Task
    group: Group
    why: str
    xp: int = 0  # what finishing it is worth, before the daily limit


def rank(tasks: list[Task], now: datetime) -> list[Ranked]:
    """Order open tasks. `now` is local time, the same as the due dates."""
    rows = [_place(task, now) for task in tasks]
    rows.sort(key=lambda row: row[0])
    return [ranked for _, ranked in rows]


def _place(task: Task, now: datetime) -> tuple:
    """Return the sort key and the result for one task."""
    order = list(Group).index

    def placed(group: Group, key: tuple, why: str) -> tuple:
        full_key = (order(group), *key, task.created_at, task.id)
        return full_key, Ranked(task, group, why, xp=xp_for(task))

    if task.pinned_position is not None:
        return placed(Group.PINNED, (task.pinned_position,), "Pinned by you")

    if task.due_date is None:
        return placed(Group.NO_DUE_DATE, (), "No due date")

    due_at = datetime.combine(task.due_date, task.due_time or time.max)
    if due_at < now:
        return placed(Group.OVERDUE, (due_at,), _overdue_text(task, now))

    at = f" at {_clock(task.due_time)}" if task.due_time else ""
    days = (task.due_date - now.date()).days
    if days == 0:
        return placed(Group.DUE_TODAY, (due_at,), f"Due today{at}")

    when = "tomorrow" if days == 1 else f"in {days} days"
    return placed(Group.UPCOMING, (due_at,), f"Due {when}{at}")


def xp_for(task: Task) -> int:
    """Harder tasks are worth a little more."""
    return XP[Difficulty(task.difficulty)]


def _clock(value: time) -> str:
    minutes = f":{value.minute:02}" if value.minute else ""
    return f"{value.hour % 12 or 12}{minutes} {'AM' if value.hour < 12 else 'PM'}"


def _overdue_text(task: Task, now: datetime) -> str:
    days = (now.date() - task.due_date).days
    if days == 0:  # only possible when a time was given
        return f"Overdue since {_clock(task.due_time)} today"
    return f"Overdue by {days} day{'' if days == 1 else 's'}"
