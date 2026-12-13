from datetime import datetime

from pydantic import BaseModel


class Reminder(BaseModel):
    """One reminder, as a tool reports it. `at` is local time.

    The id stays the same for the same reminder, so it is never sent twice.
    """

    id: str
    item_id: int
    title: str
    message: str
    at: datetime


class ReminderStatus(BaseModel):
    last_run: datetime | None  # local time
