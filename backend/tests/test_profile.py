import pytest

from app.core.files import service as files

URL = "/api/v1/profile"
PNG = b"\x89PNG\r\n\x1a\n" + b"picture"


@pytest.fixture
def api(client):
    """A signed-in client."""
    token = client.post("/api/v1/auth/setup", json={"pin": "482913"}).json()["token"]
    client.headers["Authorization"] = f"Bearer {token}"
    return client


def upload(api, data: bytes, slot: str = "picture", name: str = "me.png"):
    return api.put(f"{URL}/{slot}", files={"file": (name, data)})


def saved_files(tmp_path) -> list[bytes]:
    folder = tmp_path / "files"
    return [path.read_bytes() for path in folder.iterdir()] if folder.exists() else []


def test_pictures_need_a_signed_in_request(client):
    assert client.get(URL).status_code == 401
    assert upload(client, PNG).status_code == 401


def test_there_are_no_pictures_at_first(api):
    assert api.get(URL).json() == {"picture": None, "cover": None}
    assert api.get(f"{URL}/picture").status_code == 404


@pytest.mark.parametrize(
    ("data", "content_type"),
    [
        (PNG, "image/png"),
        (b"\xff\xd8\xff\xe0picture", "image/jpeg"),
        (b"GIF89apicture", "image/gif"),
        (b"RIFF\x00\x00\x00\x00WEBPpicture", "image/webp"),
    ],
)
def test_a_picture_is_saved_and_sent_back(api, data, content_type):
    assert upload(api, data).status_code == 200

    response = api.get(f"{URL}/picture")

    assert response.content == data
    assert response.headers["content-type"] == content_type
    assert response.headers["x-content-type-options"] == "nosniff"


def test_picture_and_cover_are_separate(api):
    upload(api, PNG + b"one", "picture")
    upload(api, PNG + b"two", "cover")

    assert api.get(f"{URL}/picture").content == PNG + b"one"
    assert api.get(f"{URL}/cover").content == PNG + b"two"


def test_a_new_picture_replaces_the_old_file(api, tmp_path):
    first = upload(api, PNG + b"old").json()["picture"]

    second = upload(api, PNG + b"new").json()["picture"]

    assert second != first
    assert saved_files(tmp_path) == [PNG + b"new"]


@pytest.mark.parametrize(
    "data",
    [b"", b"just text", b"<svg xmlns='http://www.w3.org/2000/svg'></svg>"],
)
def test_only_pictures_are_accepted(api, tmp_path, data):
    assert upload(api, data).status_code == 415
    assert saved_files(tmp_path) == []


def test_a_picture_that_is_too_large_is_refused(api, tmp_path, monkeypatch):
    monkeypatch.setattr(files, "MAX_BYTES", len(PNG))

    assert upload(api, PNG).status_code == 200
    assert upload(api, PNG + b"x").status_code == 413
    assert saved_files(tmp_path) == [PNG]


def test_the_name_sent_is_never_used_as_a_path(api, tmp_path):
    upload(api, PNG, name="../../escape.png")

    assert saved_files(tmp_path) == [PNG]
    assert not (tmp_path.parent / "escape.png").exists()


def test_there_are_only_two_slots(api):
    assert upload(api, PNG, "banner").status_code == 422
