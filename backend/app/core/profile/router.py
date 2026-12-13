from enum import StrEnum
from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.core.clock import utc_now
from app.core.db import get_session
from app.core.files import service as files
from app.core.profile.schemas import ProfileReply

MODULE = "profile"


class Slot(StrEnum):
    PICTURE = "picture"
    COVER = "cover"


ITEM_IDS = {Slot.PICTURE: 1, Slot.COVER: 2}

router = APIRouter(prefix="/profile", tags=["profile"])

SessionDep = Annotated[Session, Depends(get_session)]
FolderDep = Annotated[Path, Depends(files.get_files_dir)]


def image_type(data: bytes) -> tuple[str, str] | None:
    """Decided by the file's first bytes, not by its name. No SVG: it can run code."""
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png", ".png"
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg", ".jpg"
    if data.startswith((b"GIF87a", b"GIF89a")):
        return "image/gif", ".gif"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp", ".webp"
    return None


@router.get("")
def get_profile(session: SessionDep) -> ProfileReply:
    ids = {}
    for slot, item_id in ITEM_IDS.items():
        saved = files.latest(session, MODULE, item_id)
        ids[slot.value] = saved.id if saved else None
    return ProfileReply(**ids)


@router.put("/{slot}")
def change_picture(
    slot: Slot, file: UploadFile, session: SessionDep, folder: FolderDep
) -> ProfileReply:
    # One byte over the limit is enough to know it is too large.
    data = file.file.read(files.MAX_BYTES + 1)
    kind = image_type(data)
    if kind is None:
        raise HTTPException(
            status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            "Choose a PNG, JPG, WEBP or GIF picture.",
        )
    content_type, suffix = kind
    try:
        files.replace(
            session,
            folder,
            MODULE,
            ITEM_IDS[slot],
            data=data,
            original_name=file.filename or "picture",
            content_type=content_type,
            suffix=suffix,
            now=utc_now(),
        )
    except files.FileTooLarge:
        raise HTTPException(
            status.HTTP_413_CONTENT_TOO_LARGE, "The picture is larger than 20 MB."
        ) from None
    return get_profile(session)


@router.get("/{slot}")
def get_picture(slot: Slot, session: SessionDep, folder: FolderDep) -> FileResponse:
    saved = files.latest(session, MODULE, ITEM_IDS[slot])
    if saved is None or not (folder / saved.stored_name).is_file():
        raise HTTPException(status.HTTP_404_NOT_FOUND, "No picture yet")
    return FileResponse(
        folder / saved.stored_name,
        media_type=saved.content_type,
        headers={"X-Content-Type-Options": "nosniff"},
    )
