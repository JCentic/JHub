"""Saving and finding files.

The name on disk is random, so a name sent by the browser never becomes a path.
"""

from contextlib import suppress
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


def list_for(session: Session, module: str, item_id: int) -> list[StoredFile]:
    return list(session.scalars(_of(module, item_id).order_by(StoredFile.id)))


def get(
    session: Session, module: str, item_id: int, file_id: int, *, deleted: bool = False
) -> StoredFile | None:
    """One file of this item. `deleted` looks in the trash instead."""
    row = session.get(StoredFile, file_id)
    if row is None or (row.module, row.item_id) != (module, item_id):
        return None
    return row if (row.deleted_at is not None) == deleted else None


def trashed(session: Session, module: str) -> list[StoredFile]:
    query = select(StoredFile).where(
        StoredFile.module == module, StoredFile.deleted_at.is_not(None)
    )
    return list(session.scalars(query))


def every_file(session: Session, module: str, item_id: int) -> list[StoredFile]:
    """All files of one item, trashed ones too."""
    query = select(StoredFile).where(
        StoredFile.module == module, StoredFile.item_id == item_id
    )
    return list(session.scalars(query))


def unlink(folder: Path, names: list[str]) -> None:
    """Remove from disk. Call after the rows are gone and committed."""
    for name in names:
        # A file another program has open is left behind, not an error.
        with suppress(OSError):
            (folder / name).unlink(missing_ok=True)


def add(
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
    if len(data) > MAX_BYTES:
        raise FileTooLarge
    folder.mkdir(parents=True, exist_ok=True)
    new = StoredFile(
        module=module,
        item_id=item_id,
        stored_name=f"{uuid4().hex}{suffix}",
        original_name=_clean(original_name),
        content_type=content_type,
        size=len(data),
        created_at=now,
    )
    path = folder / new.stored_name
    path.write_bytes(data)
    try:
        session.add(new)
        session.commit()
    except Exception:
        path.unlink(missing_ok=True)
        raise
    return new


def replace(
    session: Session, folder: Path, module: str, item_id: int, **details
) -> StoredFile:
    """Keep one file for this item. The one it replaces is removed for good."""
    old = list_for(session, module, item_id)
    new = add(session, folder, module, item_id, **details)
    for row in old:
        session.delete(row)
    session.commit()
    # Only after the commit, so a failure never loses the file still in use.
    unlink(folder, [row.stored_name for row in old])
    return new


def _clean(name: str) -> str:
    """The name to show and download as, without any folders."""
    name = name.replace("\\", "/").rsplit("/", 1)[-1]
    name = "".join(c for c in name if c.isprintable()).strip()
    return name[-255:] or "file"


def _of(module: str, item_id: int):
    """The files of one item that are not in the trash."""
    return select(StoredFile).where(
        StoredFile.module == module,
        StoredFile.item_id == item_id,
        StoredFile.deleted_at.is_(None),
    )
