from pathlib import Path
from types import ModuleType

from fastapi import Depends, FastAPI
from fastapi.middleware.trustedhost import TrustedHostMiddleware

from app.core.auth.dependencies import require_login
from app.core.auth.router import router as auth_router
from app.core.errors import add_error_ids
from app.core.external import add_external_apps, read_apps
from app.core.health import router as health_router
from app.core.jobs import lifespan
from app.core.pages import add_fresh_pages
from app.core.profile.router import router as profile_router
from app.core.reminders.router import router as reminders_router
from app.core.trash.router import router as trash_router
from app.core.xp.router import router as xp_router
from app.modules import MODULES

FRONTEND_DIST = Path(__file__).resolve().parents[2] / "frontend" / "dist"

# Refuses requests sent to any other name, so a website cannot point its own
# address at this computer and talk to JHub.
ALLOWED_HOSTS = ["127.0.0.1", "localhost"]


def create_app(
    frontend_dist: Path = FRONTEND_DIST,
    modules: list[ModuleType] = MODULES,
    docs: bool = True,
    external_apps: list[dict] | None = None,
) -> FastAPI:
    # The API pages are for development. Daily use turns them off.
    hidden = {} if docs else {"docs_url": None, "redoc_url": None, "openapi_url": None}
    app = FastAPI(title="JHub", lifespan=lifespan, **hidden)
    app.state.trash = [m.trash for m in modules if hasattr(m, "trash")]
    app.state.reminders = [m.reminders for m in modules if hasattr(m, "reminders")]
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=ALLOWED_HOSTS)
    add_error_ids(app)
    add_fresh_pages(app)
    app.include_router(health_router, prefix="/api")
    app.include_router(auth_router, prefix="/api/v1")
    core_routers = (xp_router, profile_router, trash_router, reminders_router)
    for core_router in core_routers:
        app.include_router(
            core_router, prefix="/api/v1", dependencies=[Depends(require_login)]
        )
    # Every tool needs a signed-in request, so a new one is protected by default.
    for module in modules:
        app.include_router(
            module.router, prefix="/api/v1", dependencies=[Depends(require_login)]
        )

    add_external_apps(app, read_apps() if external_apps is None else external_apps)

    if (frontend_dist / "index.html").is_file():
        app.frontend("/", directory=frontend_dist, fallback="index.html")
    else:

        @app.get("/")
        def screens_missing() -> dict[str, str]:
            return {"message": "Screens are not built yet. Run: npm run build"}

    return app


app = create_app()
