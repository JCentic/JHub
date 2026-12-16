"""The to-do table. Due date and time are local; other times are UTC."""

from datetime import date, datetime, time

from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base


class Task(Base):
    __tablename__ = "tasks_task"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    description: Mapped[str] = mapped_column(Text, default="")
    difficulty: Mapped[str] = mapped_column(String(10), default="medium")
    # No longer used. Kept so old data and the database stay as they are.
    estimate_minutes: Mapped[int | None]
    tag: Mapped[str | None] = mapped_column(String(50))
    due_date: Mapped[date | None]
    due_time: Mapped[time | None]
    created_at: Mapped[datetime]
    completed_at: Mapped[datetime | None]
    deleted_at: Mapped[datetime | None]
    pinned_position: Mapped[int | None]  # empty when not pinned
