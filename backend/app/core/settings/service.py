import json
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.settings.models import Setting


def get_settings(session: Session, module: str) -> dict[str, Any]:
    query = select(Setting).where(Setting.module == module)
    return {row.name: json.loads(row.value) for row in session.scalars(query)}


def save_settings(session: Session, module: str, values: dict[str, Any]) -> None:
    for name, value in values.items():
        session.merge(Setting(module=module, name=name, value=json.dumps(value)))
    session.commit()
