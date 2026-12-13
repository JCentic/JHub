"""Which reminders are waiting, and sending each one once."""

from collections.abc import Callable
from datetime import datetime, timedelta

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.core.reminders.models import SentReminder
from app.core.settings.service import get_settings, save_settings

MODULE = "reminders"
# Reminders missed while the computer was off are still shown for this long.
LOOKBACK = timedelta(days=7)
KEEP_SENT = timedelta(days=30)
# More than this at once becomes one summary, not a pile of pop-ups.
MAX_SINGLE = 3


def send_due(
    session: Session,
    tools: list,
    now: datetime,
    show: Callable[[str, str], None],
) -> list[str]:
    """Show what is due and not yet sent. `now` is local time."""
    sent = set(session.execute(select(SentReminder.module, SentReminder.reminder_id)))
    waiting = [
        (tool.NAME, reminder)
        for tool in tools
        for reminder in tool.between(session, now - LOOKBACK, now)
        if (tool.NAME, reminder.id) not in sent
    ]
    # If several were missed for one item, only the newest is worth showing.
    newest = {}
    for module, reminder in sorted(waiting, key=lambda pair: pair[1].at):
        newest[module, reminder.item_id] = reminder

    if len(newest) > MAX_SINGLE:
        show("JHub", f"{len(newest)} reminders are waiting. Open JHub to see them.")
    else:
        for reminder in newest.values():
            show(reminder.title, reminder.message)

    # Saved only after showing, so a failure tries again next time.
    for module, reminder in waiting:
        session.add(SentReminder(module=module, reminder_id=reminder.id, sent_at=now))
    session.execute(delete(SentReminder).where(SentReminder.sent_at < now - KEEP_SENT))
    save_settings(session, MODULE, {"last_run": now.isoformat()})
    return [f"{module} {reminder.id}" for module, reminder in waiting]


def last_run(session: Session) -> datetime | None:
    saved = get_settings(session, MODULE).get("last_run")
    return datetime.fromisoformat(saved) if saved else None
