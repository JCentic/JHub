import pytest
from fastapi.testclient import TestClient

from app.core.external import ROOT, read_apps
from app.main import create_app


def client_for(tmp_path, folder):
    entry = {"id": "book", "name": "Book", "folder": str(folder), "serve": ["js"]}
    app = create_app(
        frontend_dist=tmp_path / "no-screens",
        modules=[],
        external_apps=[entry],
    )
    return TestClient(app, base_url="http://127.0.0.1")


@pytest.fixture
def book(tmp_path):
    folder = tmp_path / "book"
    (folder / "js").mkdir(parents=True)
    (folder / "docs").mkdir()
    (folder / "index.html").write_text("<p>the book</p>", encoding="utf-8")
    (folder / "js" / "app.js").write_text("// app", encoding="utf-8")
    (folder / "docs" / "plan.md").write_text("private", encoding="utf-8")
    return folder


def test_serves_the_page_and_the_named_folders(tmp_path, book):
    client = client_for(tmp_path, book)
    assert "the book" in client.get("/apps/book/").text
    assert client.get("/apps/book/js/app.js").text == "// app"


def test_added_apps_are_always_asked_for_again(tmp_path, book):
    client = client_for(tmp_path, book)
    for path in ("/apps/book/", "/apps/book/js/app.js"):
        assert client.get(path).headers["cache-control"] == "no-cache"


@pytest.mark.parametrize(
    "path",
    [
        "/apps/book/docs/plan.md",
        "/apps/book/js/../docs/plan.md",
        "/apps/book/js/%2e%2e/docs/plan.md",
        "/apps/book/js/..%5cdocs%5cplan.md",
    ],
)
def test_serves_nothing_else_from_the_folder(tmp_path, book, path):
    response = client_for(tmp_path, book).get(path)
    assert response.status_code == 404
    assert "private" not in response.text


def test_a_missing_folder_says_so_and_jhub_still_starts(tmp_path):
    response = client_for(tmp_path, tmp_path / "moved").get("/apps/book/")
    assert response.status_code == 404
    assert "Book was not found" in response.text


def test_the_real_list_is_complete():
    for entry in read_apps():
        assert entry["id"] and entry["name"] and entry["icon"] and entry["color"]
        assert entry["serve"]
        assert (ROOT / entry["folder"]).resolve() != ROOT
