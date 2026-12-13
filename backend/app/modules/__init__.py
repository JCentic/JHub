"""The one list of tools. A module never imports another module."""

from types import ModuleType

# Add each tool here when it has a router, for example: [tasks]
# A tool's __init__.py must import its models, or Alembic will not see its tables.
MODULES: list[ModuleType] = []
