"""XP rules (docs/design.md, section 6).

`give` and `take_back` do not commit, so the XP is saved together with the change
that earned it.
"""

from datetime import date

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.xp.models import XpEntry
from app.core.xp.schemas import XpReply

DAILY_LIMIT = 300
LEVEL_SIZE = 500


def give(session: Session, module: str, item_id: int, amount: int, today: date) -> None:
    # Saved even when the limit leaves 0, so `take_back` removes the right entry.
    granted = min(amount, _left_today(session, today))
    session.add(
        XpEntry(module=module, item_id=item_id, amount=granted, earned_on=today)
    )


def take_back(session: Session, module: str, item_id: int) -> None:
    query = (
        select(XpEntry)
        .where(XpEntry.module == module, XpEntry.item_id == item_id)
        .order_by(XpEntry.id.desc())
        .limit(1)
    )
    entry = session.scalar(query)
    if entry:
        session.delete(entry)


def status(session: Session, today: date) -> XpReply:
    total = session.scalar(select(func.coalesce(func.sum(XpEntry.amount), 0)))
    return XpReply(
        total=total,
        level=total // LEVEL_SIZE + 1,
        into_level=total % LEVEL_SIZE,
        level_size=LEVEL_SIZE,
        left_today=_left_today(session, today),
    )


def _left_today(session: Session, today: date) -> int:
    query = select(func.coalesce(func.sum(XpEntry.amount), 0)).where(
        XpEntry.earned_on == today
    )
    return max(DAILY_LIMIT - session.scalar(query), 0)
