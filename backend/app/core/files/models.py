from datetime import datetime

from sqlalchemy import Index, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base


class StoredFile(Base):
    """One saved file. The file is on disk; this row says whose it is."""

    __tablename__ = "core_file"
    __table_args__ = (Index("ix_core_file_item", "module", "item_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    module: Mapped[str] = mapped_column(String(50))
    item_id: Mapped[int]
    stored_name: Mapped[str] = mapped_column(String(50), unique=True)
    original_name: Mapped[str] = mapped_column(String(255))
    content_type: Mapped[str] = mapped_column(String(100))
    size: Mapped[int]
    created_at: Mapped[datetime]  # UTC
    deleted_at: Mapped[datetime | None]  # set while it is in the trash
