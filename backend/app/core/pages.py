"""Makes sure the screens shown are the ones from the latest update."""

from fastapi import FastAPI, Request


def add_fresh_pages(app: FastAPI) -> None:
    @app.middleware("http")
    async def check_for_newer(request: Request, call_next):
        response = await call_next(request)
        # The page names the scripts and styles to load, so it has to be asked
        # for each time. Those files get a new name when they change.
        # Added apps keep their file names, so all of theirs are asked for again.
        is_page = response.headers.get("content-type", "").startswith("text/html")
        if is_page or request.url.path.startswith("/apps/"):
            response.headers["Cache-Control"] = "no-cache"
        return response
