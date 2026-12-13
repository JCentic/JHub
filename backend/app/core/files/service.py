"""Saving and finding files.

The name on disk is random, so a name sent by the browser never becomes a path.
"""

from datetime import datetime
from pathlib import Path
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_data_dir
from app.core.files.models import StoredFile

MAX_BYTES = 20 * 1024 * 1024


class FileTooLarge(Exception):
    pass


def get_files_dir() -> Path:
    return get_data_dir() / "files"


def latest(session: Session, module: str, item_id: int) -> StoredFile | None:
    query = _of(module, item_id).order_by(StoredFile.id.desc()).limit(1)
    return session.scalar(query)


def replace(
    session: Session,
    folder: Path,
    module: str,
    item_id: int,
    *,
    data: bytes,
    original_name: str,
    content_type: str,
    suffix: str,
    now: datetime,
) -> StoredFile:
    """Keep one file for this item. The one it replaces is removed for good."""
    if len(data) > MAX_BYTES:
        raise FileTooLarge
    folder.mkdir(parents=True, exist_ok=True)
    old = list(session.scalars(_of(module, item_id)))
    new = StoredFile(
        module=module,
        item_id=item_id,
        stored_name=f"{uuid4().hex}{suffix}",
        original_name=original_name[:255],
        content_type=content_type,
        size=len(data),
        created_at=now,
    )
    path = folder / new.stored_name
    path.write_bytes(data)
    try:
        session.add(new)
        for row in old:
            session.delete(row)
        session.commit()
    except Exception:
        path.unlink(missing_ok=True)
        raise
    # Only after the commit, so a failure never loses the file still in use.
    for row in old:
        (folder / row.stored_name).unlink(missing_ok=True)
    return new


def _of(module: str, item_id: int):
    return select(StoredFile).where(
        StoredFile.module == module, StoredFile.item_id == item_id
    )
