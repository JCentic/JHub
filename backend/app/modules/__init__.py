"""The one list of tools. A module never imports another module."""

from types import ModuleType

from app.modules import tasks

# Add each tool here when it has a router.
# A tool's __init__.py must import its models, or Alembic will not see its tables.
MODULES: list[ModuleType] = [tasks]
