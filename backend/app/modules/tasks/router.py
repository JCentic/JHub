"""Task addresses. main.py puts them under /api/v1 and requires a token."""

from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.core.clock import local_now, utc_now
from app.core.db import get_session
from app.core.files import service as files
from app.modules.tasks import service
from app.modules.tasks.schemas import (
    FileReply,
    PinRequest,
    RankedTaskReply,
    RankingSettings,
    RankingSettingsUpdate,
    TaskCreate,
    TaskReply,
    TaskUpdate,
)

router = APIRouter(prefix="/tasks", tags=["tasks"])

SessionDep = Annotated[Session, Depends(get_session)]
FolderDep = Annotated[Path, Depends(files.get_files_dir)]

NOT_FOUND = HTTPException(status.HTTP_404_NOT_FOUND, "Task not found")
NO_FILE = HTTPException(status.HTTP_404_NOT_FOUND, "File not found")
NEEDS_DATE = HTTPException(
    status.HTTP_422_UNPROCESSABLE_CONTENT, "A due time needs a due date"
)


@router.get("", response_model=list[RankedTaskReply])
def list_tasks(session: SessionDep, done: bool = False):
    if done:
        return service.list_tasks(session, done=True)
    return [
        RankedTaskReply(
            **TaskReply.model_validate(item.task).model_dump(),
            group=item.group,
            why=item.why,
            score=item.score,
            warning=item.warning,
            xp=item.xp,
            needed_hours=item.needed_hours,
            free_hours=item.free_hours,
        )
        for item in service.list_ranked(session, local_now())
    ]


@router.post("", response_model=TaskReply, status_code=status.HTTP_201_CREATED)
def create_task(body: TaskCreate, session: SessionDep):
    try:
        return service.create_task(session, body, utc_now())
    except service.TimeWithoutDate:
        raise NEEDS_DATE from None


# Fixed words must come before /{task_id}, or they would be read as an id.
@router.get("/settings")
def get_settings(session: SessionDep) -> RankingSettings:
    return service.load_settings(session)


@router.patch("/settings")
def change_settings(
    body: RankingSettingsUpdate, session: SessionDep
) -> RankingSettings:
    return service.change_settings(session, body)


@router.get("/trash", response_model=list[TaskReply])
def list_deleted(session: SessionDep):
    return service.list_deleted(session)


@router.get("/{task_id}", response_model=TaskReply)
def get_task(task_id: int, session: SessionDep):
    try:
        return service.get_task(session, task_id)
    except service.TaskNotFound:
        raise NOT_FOUND from None


@router.patch("/{task_id}", response_model=TaskReply)
def update_task(task_id: int, body: TaskUpdate, session: SessionDep):
    try:
        return service.update_task(session, task_id, body)
    except service.TaskNotFound:
        raise NOT_FOUND from None
    except service.TimeWithoutDate:
        raise NEEDS_DATE from None


@router.put("/{task_id}/pin", response_model=TaskReply)
def pin_task(task_id: int, body: PinRequest, session: SessionDep):
    try:
        return service.pin_task(session, task_id, body.position)
    except service.TaskNotFound:
        raise NOT_FOUND from None


@router.delete("/{task_id}/pin", response_model=TaskReply)
def unpin_task(task_id: int, session: SessionDep):
    try:
        return service.unpin_task(session, task_id)
    except service.TaskNotFound:
        raise NOT_FOUND from None


@router.post("/{task_id}/finish", response_model=TaskReply)
def finish_task(task_id: int, session: SessionDep):
    try:
        return service.finish_task(session, task_id, utc_now(), local_now().date())
    except service.TaskNotFound:
        raise NOT_FOUND from None


@router.post("/{task_id}/reopen", response_model=TaskReply)
def reopen_task(task_id: int, session: SessionDep):
    try:
        return service.reopen_task(session, task_id)
    except service.TaskNotFound:
        raise NOT_FOUND from None


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int, session: SessionDep) -> None:
    try:
        service.delete_task(session, task_id, utc_now())
    except service.TaskNotFound:
        raise NOT_FOUND from None


@router.post("/{task_id}/restore", response_model=TaskReply)
def restore_task(task_id: int, session: SessionDep):
    try:
        return service.restore_task(session, task_id)
    except service.TaskNotFound:
        raise NOT_FOUND from None


@router.get("/{task_id}/files", response_model=list[FileReply])
def list_attachments(task_id: int, session: SessionDep):
    try:
        return service.list_attachments(session, task_id)
    except service.TaskNotFound:
        raise NOT_FOUND from None


@router.post(
    "/{task_id}/files",
    response_model=FileReply,
    status_code=status.HTTP_201_CREATED,
)
def add_attachment(
    task_id: int, file: UploadFile, session: SessionDep, folder: FolderDep
):
    # One byte over the limit is enough to know it is too large.
    data = file.file.read(files.MAX_BYTES + 1)
    try:
        return service.add_attachment(
            session, folder, task_id, file.filename or "file", data, utc_now()
        )
    except service.TaskNotFound:
        raise NOT_FOUND from None
    except files.FileTooLarge:
        raise HTTPException(
            status.HTTP_413_CONTENT_TOO_LARGE, "The file is larger than 20 MB."
        ) from None
    except service.FileTypeRefused:
        raise HTTPException(
            status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            "Choose a PDF, picture, Word, Excel, PowerPoint or text file.",
        ) from None


@router.get("/{task_id}/files/{file_id}")
def download_attachment(
    task_id: int, file_id: int, session: SessionDep, folder: FolderDep
) -> FileResponse:
    try:
        row = service.get_attachment(session, task_id, file_id)
    except service.TaskNotFound:
        raise NOT_FOUND from None
    except service.AttachmentNotFound:
        raise NO_FILE from None
    if not (folder / row.stored_name).is_file():
        raise NO_FILE
    # Sent as a download, so the browser never runs what is inside.
    return FileResponse(
        folder / row.stored_name,
        media_type=row.content_type,
        filename=row.original_name,
        headers={"X-Content-Type-Options": "nosniff"},
    )


@router.delete("/{task_id}/files/{file_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_attachment(task_id: int, file_id: int, session: SessionDep) -> None:
    try:
        service.remove_attachment(session, task_id, file_id, utc_now())
    except service.TaskNotFound:
        raise NOT_FOUND from None
    except service.AttachmentNotFound:
        raise NO_FILE from None


@router.post("/{task_id}/files/{file_id}/restore", response_model=FileReply)
def restore_attachment(task_id: int, file_id: int, session: SessionDep):
    try:
        return service.restore_attachment(session, task_id, file_id)
    except service.TaskNotFound:
        raise NOT_FOUND from None
    except service.AttachmentNotFound:
        raise NO_FILE from None
