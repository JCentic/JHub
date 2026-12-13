from datetime import date

from sqlalchemy import Index, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base


class XpEntry(Base):
    """XP earned by finishing one item. Kept even after the item is removed."""

    __tablename__ = "core_xp"
    # Not unique: a new item may get the id of one that was removed for good.
    __table_args__ = (Index("ix_core_xp_item", "module", "item_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    module: Mapped[str] = mapped_column(String(50))
    item_id: Mapped[int]
    amount: Mapped[int]
    earned_on: Mapped[date]  # local date, for the daily limit
