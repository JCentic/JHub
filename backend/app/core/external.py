"""Apps that live in their own folder and are shown inside JHub.

The screens and the server read the same list, so adding an app is one entry.
Only the app's index.html and the folders it names are served. Its Git history,
documents and packages stay private.
"""

import json
from html import escape
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse, HTMLResponse, Response
from fastapi.staticfiles import StaticFiles

ROOT = Path(__file__).resolve().parents[3]
APPS_FILE = ROOT / "frontend" / "src" / "core" / "external-apps.json"


def read_apps(file: Path = APPS_FILE) -> list[dict]:
    return json.loads(file.read_text(encoding="utf-8"))


def add_external_apps(app: FastAPI, apps: list[dict]) -> None:
    for entry in apps:
        # A relative folder is counted from the JHub folder.
        _add(app, entry["id"], entry["name"], ROOT / entry["folder"], entry["serve"])


def _add(app: FastAPI, app_id: str, name: str, folder: Path, serve: list[str]) -> None:
    base = f"/apps/{app_id}"

    def page() -> Response:
        index = folder / "index.html"
        if index.is_file():
            return FileResponse(index)
        # Without this, the address would show JHub inside its own frame.
        return HTMLResponse(
            '<meta name="color-scheme" content="dark">'
            f"<p>{escape(name)} was not found in {escape(str(folder.resolve()))}.</p>",
            status_code=404,
        )

    app.add_api_route(f"{base}/", page, include_in_schema=False)
    for part in serve:
        if (folder / part).is_dir():
            app.mount(f"{base}/{part}", StaticFiles(directory=folder / part))
