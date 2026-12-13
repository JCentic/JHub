from io import BytesIO
from zipfile import ZipFile

import pytest

from app.core.files import service as files

TASKS = "/api/v1/tasks"
PDF = b"%PDF-1.7 instructions"


@pytest.fixture
def api(client):
    """A signed-in client."""
    token = client.post("/api/v1/auth/setup", json={"pin": "482913"}).json()["token"]
    client.headers["Authorization"] = f"Bearer {token}"
    return client


@pytest.fixture
def url(api) -> str:
    """The files address of a new task."""
    task = api.post(TASKS, json={"title": "Report"}).json()
    return f"{TASKS}/{task['id']}/files"


def upload(api, url: str, data: bytes = PDF, name: str = "brief.pdf"):
    return api.post(url, files={"file": (name, data)})


def office_file(folder: str) -> bytes:
    buffer = BytesIO()
    with ZipFile(buffer, "w") as archive:
        archive.writestr("[Content_Types].xml", "<Types/>")
        archive.writestr(f"{folder}/document.xml", "<document/>")
    return buffer.getvalue()


def test_files_need_a_signed_in_request(client):
    assert client.get(f"{TASKS}/1/files").status_code == 401
    assert upload(client, f"{TASKS}/1/files").status_code == 401


def test_a_file_is_saved_listed_and_downloaded(api, url):
    created = upload(api, url)
    assert created.status_code == 201
    file_id = created.json()["id"]

    assert api.get(url).json() == [{"id": file_id, "name": "brief.pdf", "size": 21}]

    response = api.get(f"{url}/{file_id}")
    assert response.content == PDF
    assert response.headers["content-type"] == "application/pdf"
    assert response.headers["content-disposition"].startswith("attachment")
    assert response.headers["x-content-type-options"] == "nosniff"


@pytest.mark.parametrize(
    ("name", "data"),
    [
        ("notes.txt", b"Read chapter 2"),
        ("essay.DOCX", office_file("word")),
        ("grades.xlsx", office_file("xl")),
        ("slides.pptx", office_file("ppt")),
        ("photo.png", b"\x89PNG\r\n\x1a\npicture"),
    ],
)
def test_study_files_are_accepted(api, url, name, data):
    assert upload(api, url, data, name).status_code == 201


@pytest.mark.parametrize(
    ("name", "data"),
    [
        ("setup.exe", b"MZ\x00\x00program"),
        ("fake.pdf", b"not a pdf"),
        ("fake.docx", b"not a zip"),
        ("wrong.docx", office_file("xl")),
        ("binary.txt", b"MZ\x00\x00program"),
        ("empty.txt", b""),
        ("page.html", b"<script>alert(1)</script>"),
    ],
)
def test_other_files_are_refused(api, url, name, data):
    assert upload(api, url, data, name).status_code == 415
    assert api.get(url).json() == []


def test_a_file_that_is_too_large_is_refused(api, url, monkeypatch):
    monkeypatch.setattr(files, "MAX_BYTES", len(PDF))

    assert upload(api, url).status_code == 201
    assert upload(api, url, PDF + b"x").status_code == 413


def test_folders_in_the_name_are_dropped(api, url, tmp_path):
    created = upload(api, url, name="../../escape.pdf")

    assert created.json()["name"] == "escape.pdf"
    assert not (tmp_path.parent / "escape.pdf").exists()


def test_removing_moves_to_the_trash_and_restore_brings_it_back(api, url, tmp_path):
    file_id = upload(api, url).json()["id"]

    assert api.delete(f"{url}/{file_id}").status_code == 204
    assert api.get(url).json() == []
    assert api.get(f"{url}/{file_id}").status_code == 404
    assert len(list((tmp_path / "files").iterdir())) == 1

    assert api.post(f"{url}/{file_id}/restore").status_code == 200
    assert api.get(f"{url}/{file_id}").content == PDF


def test_a_file_cannot_be_reached_through_another_task(api, url):
    file_id = upload(api, url).json()["id"]
    other = api.post(TASKS, json={"title": "Other"}).json()["id"]

    assert api.get(f"{TASKS}/{other}/files/{file_id}").status_code == 404
    assert api.delete(f"{TASKS}/{other}/files/{file_id}").status_code == 404


def test_a_trashed_task_hides_its_files_until_restored(api, url):
    upload(api, url)
    task_url = url.removesuffix("/files")

    api.delete(task_url)
    assert api.get(url).status_code == 404

    api.post(f"{task_url}/restore")
    assert len(api.get(url).json()) == 1
