"""The ranking rule on its own, without a database."""

from datetime import date, datetime, time, timedelta
from itertools import count

from app.modules.tasks.models import Task
from app.modules.tasks.ranking import Group, rank

MONDAY = date(2026, 3, 2)
NOW = datetime.combine(MONDAY, time(9, 0))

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
    return [item.task.title for item in rank(tasks, now)]


def only(item: Task, now: datetime = NOW):
    return rank([item], now)[0]


def test_the_sooner_deadline_comes_first_whatever_the_difficulty():
    email = task("Email", 2, difficulty="easy")
    reading = task("Reading", 1, difficulty="easy")
    report = task("Report", 3, difficulty="hard")

    ranked = rank([email, report, reading], NOW)

    assert [item.task.title for item in ranked] == ["Reading", "Email", "Report"]
    assert [item.why for item in ranked] == [
        "Due tomorrow",
        "Due in 2 days",
        "Due in 3 days",
    ]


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

    ranked = rank([second, first], NOW)

    assert [item.task.title for item in ranked] == ["first", "second"]
    assert {item.group for item in ranked} == {Group.PINNED}


def test_oldest_overdue_first():
    assert titles([task("newer", -1), task("older", -4)]) == ["older", "newer"]
    assert only(task("older", -2)).why == "Overdue by 2 days"


def test_due_today_by_time_then_age():
    tasks = [
        task("end of day, newer", 0),
        task("end of day, older", 0, created_at=NOW - timedelta(days=1)),
        task("noon", 0, due_time=time(12, 0)),
    ]

    assert titles(tasks) == ["noon", "end of day, older", "end of day, newer"]


def test_a_time_that_has_passed_today_is_overdue():
    result = only(task("early", 0, due_time=time(8, 0)))

    assert result.group == Group.OVERDUE
    assert result.why == "Overdue since 8 AM today"


def test_no_due_time_means_end_of_day():
    late = datetime.combine(MONDAY, time(23, 30))

    assert only(task("today", 0), now=late).group == Group.DUE_TODAY


def test_the_reason_says_the_time():
    today = only(task("Report", 0, due_time=time(17, 0)))
    later = only(task("Report", 3, due_time=time(9, 30)))

    assert today.why == "Due today at 5 PM"
    assert later.why == "Due in 3 days at 9:30 AM"


def test_same_due_date_uses_age():
    newer = task("newer", 1)
    older = task("older", 1, created_at=NOW - timedelta(days=1))
    later = task("later", 2)

    assert titles([later, newer, older]) == ["older", "newer", "later"]


def test_oldest_undated_first():
    newer = task("newer")
    older = task("older", created_at=NOW - timedelta(days=1))

    assert titles([newer, older]) == ["older", "newer"]
