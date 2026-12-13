"""Where JHub keeps its data.

Development data is the default, so an experiment never touches real tasks.
Real data is used only when JHUB_ENV is "real".
"""

import os
from collections.abc import Mapping
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[3]


def get_data_dir(env: Mapping[str, str] = os.environ) -> Path:
    if env.get("JHUB_DATA_DIR"):
        return Path(env["JHUB_DATA_DIR"])
    if env.get("JHUB_ENV") == "real":
        return Path(env["LOCALAPPDATA"]) / "JHub"
    return PROJECT_DIR / "data"


def database_path(env: Mapping[str, str] = os.environ) -> Path:
    return get_data_dir(env) / "jhub.db"
