from datetime import datetime

from pydantic import BaseModel


class TrashItem(BaseModel):
    """One removed thing, as a tool reports it. `deleted_at` is UTC."""

    kind: str
    id: int
    title: str
    detail: str
    deleted_at: datetime


class TrashReply(TrashItem):
    module: str
    days_left: int
