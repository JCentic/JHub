from datetime import datetime

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base


class SentReminder(Base):
    __tablename__ = "core_reminder_sent"

    module: Mapped[str] = mapped_column(String(50), primary_key=True)
    reminder_id: Mapped[str] = mapped_column(String(100), primary_key=True)
    sent_at: Mapped[datetime]  # local time
