from datetime import UTC, datetime


def utc_now() -> datetime:
    """The current time in UTC, without a time zone, as SQLite stores it."""
    return datetime.now(UTC).replace(tzinfo=None)
