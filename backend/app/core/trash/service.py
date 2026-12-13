from datetime import datetime, timedelta
from math import ceil
from pathlib import Path

from sqlalchemy.orm import Session

from app.core.trash.schemas import TrashReply

KEEP = timedelta(days=30)


def list_all(session: Session, tools: list, now: datetime) -> list[TrashReply]:
    """Everything removed in every tool, newest first."""
    found = [
        TrashReply(
            **item.model_dump(),
            module=tool.NAME,
            # Rounded up, so something just removed says 30 days, not 29.
            days_left=max(ceil((item.deleted_at + KEEP - now) / timedelta(days=1)), 0),
        )
        for tool in tools
        for item in tool.list_items(session)
    ]
    return sorted(found, key=lambda item: item.deleted_at, reverse=True)


def purge(
    session: Session, folder: Path, tools: list, now: datetime
) -> dict[str, list[str]]:
    """Remove for good what was deleted more than 30 days ago."""
    return {tool.NAME: tool.purge(session, folder, now - KEEP) for tool in tools}
