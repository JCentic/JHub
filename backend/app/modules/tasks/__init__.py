"""The to-do tool."""

from app.modules.tasks import models, trash  # noqa: F401  (models: for Alembic)
from app.modules.tasks.router import router

__all__ = ["router", "trash"]
