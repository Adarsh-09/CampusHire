"""Timezone helpers.

Timestamps are stored as naive UTC in the database (portable across MySQL and
SQLite) and serialised with an explicit ``Z`` suffix by the API layer.
"""
from datetime import datetime, timezone


def utcnow() -> datetime:
    """Return the current UTC time as a naive datetime."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


def isoformat(value):
    """Serialise a datetime as ISO-8601 UTC, or return None."""
    if value is None:
        return None
    return value.isoformat(timespec="seconds") + "Z"
