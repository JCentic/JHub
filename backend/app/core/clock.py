from datetime import UTC, datetime


def local_now() -> datetime:
    """The time on this computer's clock, which is what due dates use."""
    return datetime.now()


def utc_now() -> datetime:
    """The current time in UTC, without a time zone, as SQLite stores it."""
    return datetime.now(UTC).replace(tzinfo=None)
