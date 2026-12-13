from datetime import UTC, datetime, timedelta

UNIX_EPOCH = datetime(1970, 1, 1, tzinfo=UTC)


def is_aware(timestamp: datetime) -> bool:
    """Check if a timestamp is aware, i.e. has a time zone with a known offset from UTC.

    Args:
        timestamp (datetime): The timestamp to check.

    Returns:
        bool: `True` if the timestamp is aware, otherwise `False` if it is naive.
    """

    return timestamp.utcoffset() is not None


def as_instant(timestamp: datetime) -> timedelta:
    """Convert an aware timestamp to its time since the Unix epoch, so timestamps are compared as exact points in time.

    Python compares timestamps that share a time zone by their wall time and ignores `fold`, e.g. the repeated hour
    when daylight saving time ends. Subtraction from the Unix epoch respects `fold` and, unlike conversion to UTC,
    can't overflow at the limits of `datetime`, e.g. for `0001-01-01T00:00:00+01:00`.

    Args:
        timestamp (datetime): The aware timestamp to convert.

    Returns:
        timedelta: The time since the Unix epoch.
    """

    return timestamp - UNIX_EPOCH


def is_same_instant(first: datetime, second: datetime) -> bool:
    """Check if two timestamps are the same point in time if both are aware, otherwise if they are equal as is.

    Args:
        first (datetime): The first timestamp.
        second (datetime): The second timestamp.

    Returns:
        bool: `True` if the timestamps are the same, otherwise `False`.
    """

    if is_aware(first) and is_aware(second):
        return as_instant(first) == as_instant(second)
    return first == second
