"""The one list of tools. A module never imports another module."""

from types import ModuleType

# Add each tool here when it has a router, for example: [tasks]
MODULES: list[ModuleType] = []
