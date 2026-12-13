from datetime import UTC, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import pytest

from index_now.utility import timestamp

NEW_YORK = ZoneInfo("America/New_York")  # Daylight saving time ends at 02:00 on November 1, 2026.


@pytest.mark.parametrize(
    "timestamp_to_check, expected",
    [
        (datetime(2026, 12, 13, 7, 0, tzinfo=UTC), True),
        (datetime(2026, 12, 13, 8, 0, tzinfo=timezone(timedelta(hours=1))), True),
        (datetime(2026, 11, 1, 1, 30, tzinfo=NEW_YORK), True),
        (datetime(2026, 12, 13, 7, 0), False),
    ],
)
def test_is_aware(timestamp_to_check: datetime, expected: bool) -> None:
    assert timestamp.is_aware(timestamp_to_check) is expected


@pytest.mark.parametrize(
    "timestamp_to_convert, expected",
    [
        (datetime(1970, 1, 1, tzinfo=UTC), timedelta(0)),
        (datetime(1970, 1, 2, 1, 0, tzinfo=timezone(timedelta(hours=1))), timedelta(days=1)),
        (datetime(1969, 12, 31, tzinfo=UTC), timedelta(days=-1)),
        (datetime(2026, 11, 1, 1, 30, tzinfo=NEW_YORK, fold=0), datetime(2026, 11, 1, 5, 30) - datetime(1970, 1, 1)),
        (datetime(2026, 11, 1, 1, 30, tzinfo=NEW_YORK, fold=1), datetime(2026, 11, 1, 6, 30) - datetime(1970, 1, 1)),
    ],
)
def test_as_instant(timestamp_to_convert: datetime, expected: timedelta) -> None:
    assert timestamp.as_instant(timestamp_to_convert) == expected


@pytest.mark.parametrize(
    "timestamp_to_convert",
    [
        datetime(1, 1, 1, 0, 0, tzinfo=timezone(timedelta(hours=1))),  # Before 0001-01-01 in UTC.
        datetime(9999, 12, 31, 23, 59, tzinfo=timezone(timedelta(hours=-1))),  # After 9999-12-31 in UTC.
    ],
)
def test_as_instant_does_not_overflow_at_datetime_limits(timestamp_to_convert: datetime) -> None:
    timestamp.as_instant(timestamp_to_convert)


@pytest.mark.parametrize(
    "first, second, expected",
    [
        (
            datetime(2026, 12, 13, 7, 0, tzinfo=UTC),
            datetime(2026, 12, 13, 8, 0, tzinfo=timezone(timedelta(hours=1))),
            True,
        ),
        (
            datetime(2026, 12, 13, 7, 0, tzinfo=UTC),
            datetime(2026, 12, 13, 7, 0, tzinfo=timezone(timedelta(hours=1))),
            False,
        ),
        (
            datetime(2026, 11, 1, 1, 30, tzinfo=NEW_YORK, fold=0),
            datetime(2026, 11, 1, 1, 30, tzinfo=NEW_YORK, fold=1),
            False,
        ),
        (datetime(2026, 12, 13, 7, 0), datetime(2026, 12, 13, 7, 0), True),
        (datetime(2026, 12, 13, 7, 0), datetime(2026, 12, 13, 7, 0, tzinfo=UTC), False),
    ],
)
def test_is_same_instant(first: datetime, second: datetime, expected: bool) -> None:
    assert timestamp.is_same_instant(first, second) is expected
