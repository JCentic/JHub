from datetime import date, datetime, time

import pytest

from app.core.reminders import service
from app.core.reminders.router import get_sender
from app.modules.tasks import reminders
from app.modules.tasks import service as tasks
from app.modules.tasks.schemas import TaskCreate

URL = "/api/v1/reminders"
DUE = date(2026, 3, 10)  # a Tuesday, at 17:00


@pytest.fixture
def api(client):
    """A signed-in client."""
    token = client.post("/api/v1/auth/setup", json={"pin": "482913"}).json()["token"]
    client.headers["Authorization"] = f"Bearer {token}"
    return client


@pytest.fixture
def shown():
    """Stands in for Windows: what would have popped up."""
    return []


def add(session, title="Report", due_date=DUE, due_time=time(17)):
    data = TaskCreate(title=title, due_date=due_date, due_time=due_time)
    return tasks.create_task(session, data, datetime(2026, 3, 1))


def check(session, shown, when: datetime) -> None:
    service.send_due(
        session,
        [reminders],
        when,
        lambda title, message: shown.append((title, message)),
    )


def test_a_day_three_hours_and_half_an_hour_before(session, shown):
    add(session)

    check(session, shown, datetime(2026, 3, 9, 16, 59))
    assert shown == []

    check(session, shown, datetime(2026, 3, 9, 17, 0))
    check(session, shown, datetime(2026, 3, 10, 13, 59))
    assert len(shown) == 1

    check(session, shown, datetime(2026, 3, 10, 14, 0))
    check(session, shown, datetime(2026, 3, 10, 16, 29))
    assert len(shown) == 2

    check(session, shown, datetime(2026, 3, 10, 16, 30))

    message = "Due Tuesday, March 10 at 5 PM"
    assert shown == [("Report", message)] * 3


def test_a_reminder_is_sent_once(session, shown):
    add(session)

    check(session, shown, datetime(2026, 3, 9, 17, 0))
    check(session, shown, datetime(2026, 3, 9, 17, 1))

    assert len(shown) == 1


def test_a_date_without_a_time_counts_as_6_pm(session, shown):
    add(session, due_time=None)

    check(session, shown, datetime(2026, 3, 9, 17, 59))
    assert shown == []

    check(session, shown, datetime(2026, 3, 9, 18, 0))
    assert shown == [("Report", "Due Tuesday, March 10 at 6 PM")]


def test_missed_reminders_for_one_task_show_once(session, shown):
    add(session)

    # The computer was off through both reminder times.
    check(session, shown, datetime(2026, 3, 11, 8, 0))
    check(session, shown, datetime(2026, 3, 11, 8, 1))

    assert len(shown) == 1


def test_many_missed_reminders_become_one_summary(session, shown):
    for number in range(4):
        add(session, title=f"Task {number}")

    check(session, shown, datetime(2026, 3, 11, 8, 0))

    assert shown == [("JHub", "4 reminders are waiting. Open JHub to see them.")]


def test_very_old_reminders_are_left_alone(session, shown):
    add(session)

    check(session, shown, datetime(2026, 3, 20, 8, 0))

    assert shown == []


def test_finished_deleted_and_undated_tasks_are_quiet(session, shown):
    tasks.finish_task(session, add(session).id, datetime(2026, 3, 1), date(2026, 3, 1))
    tasks.delete_task(session, add(session).id, datetime(2026, 3, 1))
    add(session, due_date=None, due_time=None)

    check(session, shown, datetime(2026, 3, 10, 13, 0))

    assert shown == []


def test_a_new_due_time_reminds_again(session, shown):
    task = add(session)
    check(session, shown, datetime(2026, 3, 9, 17, 0))

    task.due_time = time(16)
    session.commit()
    check(session, shown, datetime(2026, 3, 9, 17, 1))

    assert len(shown) == 2


def test_a_failed_notification_is_tried_again(session, shown):
    add(session)

    def broken(title, message):
        raise OSError("no notifications")

    with pytest.raises(OSError):
        service.send_due(session, [reminders], datetime(2026, 3, 9, 17), broken)
    session.rollback()
    check(session, shown, datetime(2026, 3, 9, 17, 1))

    assert len(shown) == 1


def test_the_last_check_is_shown(api, session, shown):
    assert api.get(URL).json() == {"last_run": None}

    check(session, shown, datetime(2026, 3, 9, 17, 0))

    assert api.get(URL).json() == {"last_run": "2026-03-09T17:00:00"}


def test_reminders_need_a_signed_in_request(client):
    assert client.get(URL).status_code == 401
    assert client.post(f"{URL}/test").status_code == 401


def test_a_test_notification_can_be_sent(api, shown):
    api.app.dependency_overrides[get_sender] = lambda: (
        lambda title, message: shown.append(title)
    )

    assert api.post(f"{URL}/test").status_code == 204
    assert shown == ["JHub"]


def test_a_broken_notification_is_reported(api):
    def broken(title, message):
        raise OSError("no notifications")

    api.app.dependency_overrides[get_sender] = lambda: broken

    assert api.post(f"{URL}/test").status_code == 503
