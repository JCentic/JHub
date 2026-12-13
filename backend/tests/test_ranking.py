"""The ranking rule on its own, without a database."""

from datetime import date, datetime, time, timedelta
from itertools import count

from app.modules.tasks.models import Task
from app.modules.tasks.ranking import Group, rank
from app.modules.tasks.schemas import RankingSettings

MONDAY = date(2026, 3, 2)
NOW = datetime.combine(MONDAY, time(9, 0))
SETTINGS = RankingSettings()

_ids = count(1)


def task(title: str, days: int | None = None, **fields) -> Task:
    """A task due `days` after Monday, or with no due date."""
    due = None if days is None else MONDAY + timedelta(days=days)
    return Task(
        **{
            "id": next(_ids),
            "title": title,
            "difficulty": "medium",
            "due_date": due,
            "created_at": NOW,
            **fields,
        }
    )


def titles(tasks: list[Task], now: datetime = NOW) -> list[str]:
    return [item.task.title for item in rank(tasks, SETTINGS, now)]


def only(item: Task, settings: RankingSettings = SETTINGS, now: datetime = NOW):
    return rank([item], settings, now)[0]


def test_example_from_the_plan():
    email = task("Email", 2, estimate_minutes=15, difficulty="easy")
    reading = task("Reading", 1, estimate_minutes=120, difficulty="easy")
    report = task("Report", 3, estimate_minutes=600, difficulty="hard")

    ranked = rank([email, reading, report], SETTINGS, NOW)

    assert [item.task.title for item in ranked] == ["Report", "Reading", "Email"]
    assert [item.score for item in ranked] == [1.67, 0.67, 0.04]
    assert [item.warning for item in ranked] == [True, False, False]
    assert ranked[0].why == (
        "Due in 3 days, needs about 15 h (Hard), you have about 9 h"
    )


def test_groups_come_in_order():
    tasks = [
        task("undated"),
        task("upcoming", 3),
        task("today", 0),
        task("overdue", -1),
        task("pinned", pinned_position=0),
    ]

    assert titles(tasks) == ["pinned", "overdue", "today", "upcoming", "undated"]


def test_pinned_tasks_keep_my_order_even_when_overdue():
    second = task("second", -5, pinned_position=1)
    first = task("first", 10, pinned_position=0)

    ranked = rank([second, first], SETTINGS, NOW)

    assert [item.task.title for item in ranked] == ["first", "second"]
    assert {item.group for item in ranked} == {Group.PINNED}


def test_oldest_overdue_first():
    assert titles([task("newer", -1), task("older", -4)]) == ["older", "newer"]
    assert only(task("older", -2)).why == "Overdue by 2 days"


def test_due_today_by_time_then_longer_first():
    tasks = [
        task("end of day, short", 0, estimate_minutes=10),
        task("end of day, long", 0, estimate_minutes=200),
        task("noon", 0, due_time=time(12, 0)),
    ]

    assert titles(tasks) == ["noon", "end of day, long", "end of day, short"]


def test_a_time_that_has_passed_today_is_overdue():
    result = only(task("early", 0, due_time=time(8, 0)))

    assert result.group == Group.OVERDUE
    assert result.why == "Overdue since 8 AM today"


def test_no_due_time_means_end_of_day():
    late = datetime.combine(MONDAY, time(23, 30))

    assert only(task("today", 0), now=late).group == Group.DUE_TODAY


def test_no_estimate_counts_as_one_hour():
    result = only(task("vague", 0, due_time=time(17, 0)))

    assert result.why == "Due today at 5 PM, needs about 1.2 h (no estimate)"


def test_weekend_hours_are_used():
    friday = datetime.combine(MONDAY + timedelta(days=4), time(9, 0))

    result = only(task("next Monday", 7, estimate_minutes=60), now=friday)

    assert "you have about 13 h" in result.why


def test_no_free_time_warns_and_goes_first():
    settings = RankingSettings(free_hours_weekday=0, free_hours_weekend=5)
    no_time = task("no time", 1, estimate_minutes=5)
    big = task("big", 6, estimate_minutes=6000)

    ranked = rank([big, no_time], settings, NOW)

    assert [item.task.title for item in ranked] == ["no time", "big"]
    assert ranked[0].score is None
    assert ranked[0].warning


def test_same_score_uses_due_date_then_age():
    newer = task("newer", 1, estimate_minutes=60)
    older = task("older", 1, estimate_minutes=60, created_at=NOW - timedelta(days=1))
    later = task("later", 2, estimate_minutes=120)

    assert titles([later, newer, older]) == ["older", "newer", "later"]


def test_oldest_undated_first():
    newer = task("newer")
    older = task("older", created_at=NOW - timedelta(days=1))

    assert titles([newer, older]) == ["older", "newer"]


def test_hours_needed_and_free_are_reported():
    later = only(task("Report", 3, estimate_minutes=600, difficulty="hard"))
    tonight = only(task("Tonight", 0, estimate_minutes=30))

    assert (later.needed_hours, later.free_hours) == (15, 9)
    assert (tonight.needed_hours, tonight.free_hours) == (0.625, None)


def test_a_pinned_task_still_reports_its_hours():
    pinned = only(task("Report", 3, estimate_minutes=120, pinned_position=0))

    assert (pinned.needed_hours, pinned.free_hours) == (2.5, 9)
