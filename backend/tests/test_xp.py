from datetime import date

import pytest

from app.core.xp import service as xp

TASKS = "/api/v1/tasks"
MONDAY = date(2026, 3, 2)
TUESDAY = date(2026, 3, 3)


@pytest.fixture
def api(client):
    """A signed-in client."""
    token = client.post("/api/v1/auth/setup", json={"pin": "482913"}).json()["token"]
    client.headers["Authorization"] = f"Bearer {token}"
    return client


def add(api, **fields) -> int:
    response = api.post(TASKS, json={"title": "Report", **fields})
    assert response.status_code == 201, response.text
    return response.json()["id"]


def finish(api, task_id: int) -> None:
    assert api.post(f"{TASKS}/{task_id}/finish").status_code == 200


def reopen(api, task_id: int) -> None:
    assert api.post(f"{TASKS}/{task_id}/reopen").status_code == 200


def total(api) -> int:
    return api.get("/api/v1/xp").json()["total"]


def test_xp_needs_a_signed_in_request(client):
    assert client.get("/api/v1/xp").status_code == 401


def test_a_new_player_starts_at_level_one(api):
    assert api.get("/api/v1/xp").json() == {
        "total": 0,
        "level": 1,
        "into_level": 0,
        "level_size": 500,
        "left_today": 300,
    }


@pytest.mark.parametrize(
    ("fields", "worth"),
    [
        ({"estimate_minutes": 120}, 50),
        ({"estimate_minutes": 120, "difficulty": "easy"}, 40),
        ({"estimate_minutes": 120, "difficulty": "hard"}, 60),
        ({"estimate_minutes": 1}, 10),
        ({"estimate_minutes": 6000}, 120),
    ],
)
def test_finishing_earns_xp_for_the_time_needed(api, fields, worth):
    task_id = add(api, **fields)
    assert api.get(TASKS).json()[0]["xp"] == worth

    finish(api, task_id)

    assert total(api) == worth


def test_finishing_twice_earns_once(api):
    task_id = add(api, estimate_minutes=120)

    finish(api, task_id)
    finish(api, task_id)

    assert total(api) == 50


def test_reopening_takes_the_xp_back(api):
    task_id = add(api, estimate_minutes=120)
    finish(api, task_id)

    reopen(api, task_id)
    reopen(api, task_id)

    assert total(api) == 0


def test_deleting_a_finished_task_keeps_its_xp(api):
    task_id = add(api, estimate_minutes=120)
    finish(api, task_id)

    assert api.delete(f"{TASKS}/{task_id}").status_code == 204

    assert total(api) == 50


def test_a_day_earns_at_most_the_limit(api):
    ids = [add(api, estimate_minutes=6000) for _ in range(4)]
    for task_id in ids:
        finish(api, task_id)

    assert total(api) == 300
    assert api.get("/api/v1/xp").json()["left_today"] == 0

    # The fourth earned nothing, so reopening it takes nothing away.
    reopen(api, ids[3])
    assert total(api) == 300


def test_the_limit_starts_again_the_next_day(session):
    xp.give(session, "tasks", 1, 300, MONDAY)
    xp.give(session, "tasks", 2, 100, TUESDAY)
    session.commit()

    assert xp.status(session, TUESDAY).total == 400
    assert xp.status(session, TUESDAY).left_today == 200


def test_every_500_xp_is_a_level(session):
    xp.give(session, "tasks", 1, 300, MONDAY)
    xp.give(session, "tasks", 2, 250, TUESDAY)
    session.commit()

    status = xp.status(session, TUESDAY)

    assert (status.level, status.into_level) == (2, 50)


def test_a_reused_id_takes_back_only_the_newest_entry(session):
    xp.give(session, "tasks", 1, 80, MONDAY)
    session.commit()
    xp.give(session, "tasks", 1, 30, TUESDAY)
    session.commit()

    xp.take_back(session, "tasks", 1)
    session.commit()

    assert xp.status(session, TUESDAY).total == 80
