from pathlib import Path

from fastapi import FastAPI

from app.core.health import router as health_router
from app.modules import MODULES

FRONTEND_DIST = Path(__file__).resolve().parents[2] / "frontend" / "dist"


def create_app(frontend_dist: Path = FRONTEND_DIST) -> FastAPI:
    app = FastAPI(title="JHub")
    app.include_router(health_router, prefix="/api")
    for module in MODULES:
        app.include_router(module.router, prefix="/api")

    if (frontend_dist / "index.html").is_file():
        app.frontend("/", directory=frontend_dist, fallback="index.html")
    else:

        @app.get("/")
        def screens_missing() -> dict[str, str]:
            return {"message": "Screens are not built yet. Run: npm run build"}

    return app


app = create_app()
