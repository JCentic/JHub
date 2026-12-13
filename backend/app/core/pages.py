"""Makes sure the screens shown are the ones from the latest update."""

from fastapi import FastAPI, Request


def add_fresh_pages(app: FastAPI) -> None:
    @app.middleware("http")
    async def check_for_newer(request: Request, call_next):
        response = await call_next(request)
        # The page names the scripts and styles to load, so it has to be asked
        # for each time. Those files get a new name when they change.
        if response.headers.get("content-type", "").startswith("text/html"):
            response.headers["Cache-Control"] = "no-cache"
        return response
