import pytest

URL = "/api/v1/tasks"


@pytest.fixture
def api(client):
    """A signed-in client."""
    token = client.post("/api/v1/auth/setup", json={"pin": "482913"}).json()["token"]
    client.headers["Authorization"] = f"Bearer {token}"
    return client


def add(api, **fields) -> dict:
    response = api.post(URL, json={"title": "Report", **fields})
    assert response.status_code == 201, response.text
    return response.json()


def titles(api, path: str = URL) -> list[str]:
    return [task["title"] for task in api.get(path).json()]


def test_tasks_need_a_signed_in_request(client):
    assert client.get(URL).status_code == 401


def test_new_task_gets_defaults(api):
    task = add(api)

    assert task["difficulty"] == "medium"
    assert task["description"] == ""
    assert task["estimate_minutes"] is None
    assert task["completed_at"] is None


def test_all_fields_are_saved(api):
    fields = {
        "description": 'Use "APA" style & add sources',
        "difficulty": "hard",
        "estimate_minutes": 600,
        "tag": "school",
        "due_date": "2026-03-10",
        "due_time": "17:00:00",
    }

    created = add(api, **fields)
    saved = api.get(f"{URL}/{created['id']}").json()

    assert {name: saved[name] for name in fields} == fields


@pytest.mark.parametrize(
    "fields",
    [
        {"title": "   "},
        {"title": "x" * 201},
        {"difficulty": "extreme"},
        {"estimate_minutes": 0},
        {"estimate_minutes": -5},
        {"due_time": "17:00:00"},
        {"due_date": "2026-03-10", "due_time": "17:00:00+08:00"},
        {"dificulty": "hard"},
    ],
)
def test_bad_input_is_refused(api, fields):
    response = api.post(URL, json={"title": "Report", **fields})

    assert response.status_code == 422


def test_list_is_ordered_by_due_date_with_undated_last(api):
    add(api, title="someday")
    add(api, title="later", due_date="2026-03-20")
    add(api, title="sooner", due_date="2026-03-10")

    assert titles(api) == ["sooner", "later", "someday"]


def test_edit_changes_only_what_is_sent(api):
    task = add(api, tag="school", estimate_minutes=30)

    response = api.patch(f"{URL}/{task['id']}", json={"title": "Essay"})

    assert response.json()["title"] == "Essay"
    assert response.json()["tag"] == "school"
    assert response.json()["estimate_minutes"] == 30


def test_title_cannot_be_emptied(api):
    task = add(api)

    response = api.patch(f"{URL}/{task['id']}", json={"title": None})

    assert response.status_code == 422


def test_removing_the_date_removes_the_time(api):
    task = add(api, due_date="2026-03-10", due_time="17:00:00")

    response = api.patch(f"{URL}/{task['id']}", json={"due_date": None})

    assert response.json()["due_time"] is None


def test_edit_cannot_add_a_time_without_a_date(api):
    task = add(api)

    response = api.patch(f"{URL}/{task['id']}", json={"due_time": "17:00:00"})

    assert response.status_code == 422


def test_finish_and_reopen(api):
    task = add(api)

    first = api.post(f"{URL}/{task['id']}/finish").json()
    second = api.post(f"{URL}/{task['id']}/finish").json()

    assert first["completed_at"] == second["completed_at"] is not None
    assert titles(api) == []
    assert titles(api, f"{URL}?done=true") == ["Report"]

    api.post(f"{URL}/{task['id']}/reopen")

    assert titles(api) == ["Report"]


def test_delete_moves_to_trash_and_restore_brings_it_back(api):
    task = add(api, tag="school")

    assert api.delete(f"{URL}/{task['id']}").status_code == 204
    assert titles(api) == []
    assert titles(api, f"{URL}/trash") == ["Report"]
    assert api.get(f"{URL}/{task['id']}").status_code == 404

    restored = api.post(f"{URL}/{task['id']}/restore").json()

    assert restored["tag"] == "school"
    assert titles(api) == ["Report"]


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("get", "/999"),
        ("delete", "/999"),
        ("post", "/999/finish"),
        ("post", "/999/restore"),
    ],
)
def test_missing_task_is_not_found(api, method, path):
    response = api.request(method, f"{URL}{path}")

    assert response.status_code == 404


def test_list_says_why_each_task_is_there(api):
    add(api)

    task = api.get(URL).json()[0]

    assert task["group"] == "no_due_date"
    assert task["why"] == "No due date"


def pin(api, task: dict, position: int | None = None) -> None:
    body = {} if position is None else {"position": position}
    assert api.put(f"{URL}/{task['id']}/pin", json=body).status_code == 200


def test_pinning_puts_a_task_where_it_is_dropped(api):
    first, second, third = (add(api, title=name) for name in ("a", "b", "c"))

    pin(api, second)
    pin(api, third)
    pin(api, first, 1)

    assert titles(api) == ["b", "a", "c"]


def test_unpinning_returns_to_automatic_order(api):
    add(api, title="a")
    second = add(api, title="b")
    pin(api, second)

    api.delete(f"{URL}/{second['id']}/pin")

    assert titles(api) == ["a", "b"]


def test_a_restored_task_keeps_its_pin(api):
    add(api, title="a")
    second = add(api, title="b")
    pin(api, second)

    api.delete(f"{URL}/{second['id']}")
    api.post(f"{URL}/{second['id']}/restore")

    assert titles(api) == ["b", "a"]


def test_free_hours_can_be_changed(api):
    response = api.patch(f"{URL}/settings", json={"free_hours_weekday": 2})

    assert response.json()["free_hours_weekday"] == 2
    assert response.json()["free_hours_weekend"] == 5
    assert api.get(f"{URL}/settings").json() == response.json()


@pytest.mark.parametrize(
    "body",
    [
        {"free_hours_weekday": -1},
        {"free_hours_weekend": 25},
        {"multiplier_hard": 0},
        {"free_hours_weekday": None},
        {"free_hours": 3},
    ],
)
def test_bad_settings_are_refused(api, body):
    assert api.patch(f"{URL}/settings", json=body).status_code == 422
