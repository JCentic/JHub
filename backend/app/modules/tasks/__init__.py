"""The to-do tool."""

from app.modules.tasks import models  # noqa: F401  (so Alembic sees the table)
from app.modules.tasks.router import router

__all__ = ["router"]
