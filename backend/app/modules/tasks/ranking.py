"""The ranking rule (docs/ranking-rule-plan.md).

It never touches the database: tasks, settings and the current local time go in,
and the ordered list comes out. Scores are never saved, because they change as
time passes.
"""

from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from enum import StrEnum
from math import inf

from app.modules.tasks.models import Task
from app.modules.tasks.schemas import Difficulty, RankingSettings

NO_ESTIMATE_MINUTES = 60
SATURDAY = 5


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
    score: float | None = None
    warning: bool = False
    xp: int = 0  # what finishing it is worth, before the daily limit
    needed_hours: float = 0
    free_hours: float | None = None  # only for a date after today


def rank(tasks: list[Task], settings: RankingSettings, now: datetime) -> list[Ranked]:
    """Order open tasks. `now` is local time, the same as the due dates."""
    rows = [_place(task, settings, now) for task in tasks]
    rows.sort(key=lambda row: row[0])
    return [ranked for _, ranked in rows]


def _place(task: Task, settings: RankingSettings, now: datetime) -> tuple:
    """Return the sort key and the result for one task."""
    order = list(Group).index
    needed = _hours_needed(task, settings)
    have = None
    if task.due_date is not None and task.due_date > now.date():
        have = _free_hours(now.date(), task.due_date, settings)

    def placed(group: Group, key: tuple, why: str, **extra) -> tuple:
        full_key = (order(group), *key, task.created_at, task.id)
        worth = xp_for(task, settings)
        times = {"needed_hours": round(needed, 4), "free_hours": have}
        return full_key, Ranked(task, group, why, xp=worth, **times, **extra)

    if task.pinned_position is not None:
        return placed(Group.PINNED, (task.pinned_position,), "Pinned by you")

    if task.due_date is None:
        return placed(Group.NO_DUE_DATE, (), "No due date")

    due_at = datetime.combine(task.due_date, task.due_time or time.max)
    if due_at < now:
        return placed(Group.OVERDUE, (due_at,), _overdue_text(task, now))

    if task.due_date == now.date():
        at = f" at {_clock(task.due_time)}" if task.due_time else ""
        why = f"Due today{at}, needs about {_needs_text(task, needed)}"
        return placed(Group.DUE_TODAY, (due_at, -needed), why)

    score = needed / have if have > 0 else inf
    days = (task.due_date - now.date()).days
    when = "tomorrow" if days == 1 else f"in {days} days"
    why = (
        f"Due {when}, needs about {_needs_text(task, needed)}, "
        f"you have about {_hours(have)}"
    )
    return placed(
        Group.UPCOMING,
        (-score, task.due_date),
        why,
        score=round(score, 2) if have > 0 else None,
        warning=score > 1,
    )


def xp_for(task: Task, settings: RankingSettings) -> int:
    """10 XP for every 30 minutes of time needed, at least 10 and at most 120."""
    return min(max(round(_hours_needed(task, settings) * 20), 10), 120)


def _hours_needed(task: Task, settings: RankingSettings) -> float:
    multiplier = {
        Difficulty.EASY: settings.multiplier_easy,
        Difficulty.MEDIUM: settings.multiplier_medium,
        Difficulty.HARD: settings.multiplier_hard,
    }[Difficulty(task.difficulty)]
    return (task.estimate_minutes or NO_ESTIMATE_MINUTES) / 60 * multiplier


def _free_hours(today: date, due: date, settings: RankingSettings) -> float:
    """Free hours of each day after today, up to and including the due date."""
    total = 0.0
    for offset in range(1, (due - today).days + 1):
        is_weekend = (today + timedelta(days=offset)).weekday() >= SATURDAY
        total += (
            settings.free_hours_weekend if is_weekend else settings.free_hours_weekday
        )
    return total


def _hours(hours: float) -> str:
    if 0 < hours < 1:
        return f"{round(hours * 60)} min"
    return f"{round(hours, 1):g} h"


def _needs_text(task: Task, needed: float) -> str:
    notes = []
    if task.difficulty == Difficulty.HARD:
        notes.append("Hard")
    if task.estimate_minutes is None:
        notes.append("no estimate")
    return _hours(needed) + (f" ({', '.join(notes)})" if notes else "")


def _clock(value: time) -> str:
    minutes = f":{value.minute:02}" if value.minute else ""
    return f"{value.hour % 12 or 12}{minutes} {'AM' if value.hour < 12 else 'PM'}"


def _overdue_text(task: Task, now: datetime) -> str:
    days = (now.date() - task.due_date).days
    if days == 0:  # only possible when a time was given
        return f"Overdue since {_clock(task.due_time)} today"
    return f"Overdue by {days} day{'' if days == 1 else 's'}"
