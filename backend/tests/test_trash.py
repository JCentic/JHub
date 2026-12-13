from datetime import timedelta

import pytest
from fastapi.testclient import TestClient

from app.core.clock import utc_now
from app.core.reminders import job as reminders_job
from app.core.trash import job, service
from app.core.xp import service as xp
from app.main import create_app
from app.modules.tasks import trash

TASKS = "/api/v1/tasks"
TRASH = "/api/v1/trash"
PDF = b"%PDF-1.7 instructions"


@pytest.fixture
def api(client):
    """A signed-in client."""
    token = client.post("/api/v1/auth/setup", json={"pin": "482913"}).json()["token"]
    client.headers["Authorization"] = f"Bearer {token}"
    return client


def add(api, title: str = "Report") -> int:
    return api.post(TASKS, json={"title": title}).json()["id"]


def attach(api, task_id: int) -> int:
    url = f"{TASKS}/{task_id}/files"
    return api.post(url, files={"file": ("brief.pdf", PDF)}).json()["id"]


def listed(api) -> list[tuple[str, str]]:
    return [(item["kind"], item["title"]) for item in api.get(TRASH).json()]


def purge_after(session, tmp_path, days: int) -> None:
    now = utc_now() + timedelta(days=days)
    service.purge(session, tmp_path / "files", [trash], now)
    session.expire_all()


def test_the_trash_needs_a_signed_in_request(client):
    assert client.get(TRASH).status_code == 401
    assert client.post(f"{TRASH}/tasks/task/1/restore").status_code == 401


def test_removed_tasks_and_files_are_listed(api):
    kept = add(api, "Kept")
    file_id = attach(api, kept)
    api.delete(f"{TASKS}/{kept}/files/{file_id}")
    api.delete(f"{TASKS}/{add(api, 'Old')}")

    items = api.get(TRASH).json()

    assert listed(api) == [("task", "Old"), ("file", "brief.pdf")]
    assert items[1]["detail"] == "File from “Kept”"
    assert items[0]["days_left"] == 30


def test_files_of_a_removed_task_are_not_listed_alone(api):
    task_id = add(api)
    api.delete(f"{TASKS}/{task_id}/files/{attach(api, task_id)}")
    api.delete(f"{TASKS}/{task_id}")

    assert listed(api) == [("task", "Report")]


def test_restoring_brings_a_task_and_a_file_back(api):
    task_id = add(api)
    file_id = attach(api, task_id)
    api.delete(f"{TASKS}/{task_id}/files/{file_id}")

    assert api.post(f"{TRASH}/tasks/file/{file_id}/restore").status_code == 204
    api.delete(f"{TASKS}/{task_id}")
    assert api.post(f"{TRASH}/tasks/task/{task_id}/restore").status_code == 204

    assert listed(api) == []
    assert len(api.get(f"{TASKS}/{task_id}/files").json()) == 1


@pytest.mark.parametrize(
    "path", ["tasks/task/99", "tasks/file/99", "tasks/note/1", "other/task/1"]
)
def test_restoring_what_is_not_there_is_refused(api, path):
    add(api)

    assert api.post(f"{TRASH}/{path}/restore").status_code == 404


def test_nothing_is_removed_before_30_days(api, session, tmp_path):
    api.delete(f"{TASKS}/{add(api)}")

    purge_after(session, tmp_path, days=29)

    assert listed(api) == [("task", "Report")]


def test_old_trash_is_removed_with_its_files_but_keeps_xp(api, session, tmp_path):
    task_id = add(api)
    attach(api, task_id)
    api.post(f"{TASKS}/{task_id}/finish")
    api.delete(f"{TASKS}/{task_id}")
    earned = xp.status(session, utc_now().date()).total

    purge_after(session, tmp_path, days=31)

    assert listed(api) == []
    assert api.post(f"{TRASH}/tasks/task/{task_id}/restore").status_code == 404
    assert list((tmp_path / "files").iterdir()) == []
    assert xp.status(session, utc_now().date()).total == earned > 0


def test_an_old_file_is_removed_but_its_task_stays(api, session, tmp_path):
    task_id = add(api)
    api.delete(f"{TASKS}/{task_id}/files/{attach(api, task_id)}")

    purge_after(session, tmp_path, days=31)

    assert list((tmp_path / "files").iterdir()) == []
    assert api.get(f"{TASKS}/{task_id}").status_code == 200


def test_the_server_empties_old_trash_when_it_starts(monkeypatch, tmp_path):
    runs = []
    monkeypatch.setattr(job, "purge_now", runs.append)
    # Tests must never show a real notification.
    monkeypatch.setattr(reminders_job, "check_now", lambda tools: None)
    app = create_app(frontend_dist=tmp_path)

    with TestClient(app, base_url="http://127.0.0.1") as client:
        client.get("/api/health")

    assert runs == [[trash]]
