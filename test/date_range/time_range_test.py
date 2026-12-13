from datetime import UTC, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import pytest

from index_now import SitemapFilter, TimeRange
from index_now.submit.sitemap.filter.sitemap import SitemapUrl, filter_sitemap_urls

PREVIOUS_RUN = datetime(2026, 12, 12, 9, 34, 55, tzinfo=UTC)
THIS_RUN = datetime(2026, 12, 13, 7, 0, 6, tzinfo=UTC)
COPENHAGEN = timezone(timedelta(hours=1))
NEW_YORK = ZoneInfo("America/New_York")  # Daylight saving time ends at 02:00 on November 1, 2026.


@pytest.mark.parametrize(
    "date_to_check, expected",
    [
        (PREVIOUS_RUN - timedelta(hours=1), False),  # Same day, before the previous run.
        (PREVIOUS_RUN, False),  # The start is not included.
        (PREVIOUS_RUN + timedelta(seconds=1), True),
        (THIS_RUN - timedelta(hours=1), True),
        (THIS_RUN, True),  # The end is included.
        (THIS_RUN + timedelta(seconds=1), False),
        (datetime(2026, 12, 12, 11, 0, tzinfo=COPENHAGEN), True),  # 10:00 UTC, after the previous run.
        (datetime(2026, 12, 12, 10, 0, tzinfo=COPENHAGEN), False),  # 09:00 UTC, before the previous run.
    ],
)
def test_time_range_compares_full_timestamps(date_to_check: datetime, expected: bool) -> None:
    time_range = TimeRange(start=PREVIOUS_RUN, end=THIS_RUN)
    assert time_range.is_within_range(date_to_check) == expected


@pytest.mark.parametrize(
    "start, end, date_to_check, expected",
    [
        # <lastmod> with only a date has no time zone, so the dates are compared, including both start and end:
        (PREVIOUS_RUN, THIS_RUN, datetime(2026, 12, 12), True),
        (PREVIOUS_RUN, THIS_RUN, datetime(2026, 12, 13), True),
        (PREVIOUS_RUN, THIS_RUN, datetime(2026, 12, 11), False),
        (PREVIOUS_RUN, THIS_RUN, datetime(2026, 12, 14), False),
        # A range without time zone also compares the dates:
        (datetime(2026, 12, 12, 9, 0), datetime(2026, 12, 13, 7, 0), datetime(2026, 12, 12, 8, 0, tzinfo=UTC), True),
    ],
)
def test_time_range_compares_dates_without_time_zone(
    start: datetime, end: datetime, date_to_check: datetime, expected: bool
) -> None:
    time_range = TimeRange(start=start, end=end)
    assert time_range.is_within_range(date_to_check) == expected


def test_time_range_filters_sitemap_urls_modified_since_previous_run() -> None:
    sitemap_urls = [
        SitemapUrl(loc="https://example.com/before", lastmod="2026-12-12T08:00:11.639Z"),
        SitemapUrl(loc="https://example.com/after", lastmod="2026-12-12T15:30:00Z"),
        SitemapUrl(loc="https://example.com/date-only", lastmod="2026-12-12"),
        SitemapUrl(loc="https://example.com/older", lastmod="2026-12-11T12:00:00+00:00"),
        SitemapUrl(loc="https://example.com/no-lastmod"),
    ]
    sitemap_filter = SitemapFilter(date_range=TimeRange(start=PREVIOUS_RUN, end=THIS_RUN))
    assert filter_sitemap_urls(sitemap_urls, sitemap_filter) == [
        "https://example.com/after",
        "https://example.com/date-only",
        "https://example.com/no-lastmod",
    ]


@pytest.mark.parametrize(
    "time_range1, time_range2, expected",
    [
        (TimeRange(start=PREVIOUS_RUN, end=THIS_RUN), TimeRange(start=PREVIOUS_RUN, end=THIS_RUN), True),
        (
            TimeRange(start=PREVIOUS_RUN, end=THIS_RUN),
            TimeRange(start=PREVIOUS_RUN + timedelta(hours=1), end=THIS_RUN),
            False,
        ),
    ],
)
def test_time_range_equality(time_range1: TimeRange, time_range2: TimeRange, expected: bool) -> None:
    assert (time_range1 == time_range2) is expected


def test_time_range_repr() -> None:
    assert (
        repr(TimeRange(start=PREVIOUS_RUN, end=THIS_RUN))
        == "TimeRange(start=2026-12-12T09:34:55+00:00, end=2026-12-13T07:00:06+00:00)"
    )


def test_time_range_compares_exact_instants_when_daylight_saving_time_ends() -> None:
    time_range = TimeRange(
        start=datetime(2026, 11, 1, 1, 30, tzinfo=NEW_YORK, fold=0),  # 05:30 UTC.
        end=datetime(2026, 11, 1, 2, 0, tzinfo=NEW_YORK),  # 07:00 UTC.
    )
    assert time_range.is_within_range(datetime(2026, 11, 1, 1, 15, tzinfo=NEW_YORK, fold=1))  # 06:15 UTC.
    assert time_range.is_within_range(datetime(2026, 11, 1, 1, 45, tzinfo=NEW_YORK, fold=0))  # 05:45 UTC.
    assert not time_range.is_within_range(datetime(2026, 11, 1, 1, 15, tzinfo=NEW_YORK, fold=0))  # 05:15 UTC.


def test_time_range_equality_distinguishes_repeated_hour() -> None:
    end = datetime(2026, 11, 1, 2, 0, tzinfo=NEW_YORK)
    first_time = TimeRange(start=datetime(2026, 11, 1, 1, 30, tzinfo=NEW_YORK, fold=0), end=end)
    second_time = TimeRange(start=datetime(2026, 11, 1, 1, 30, tzinfo=NEW_YORK, fold=1), end=end)
    assert first_time != second_time


@pytest.mark.parametrize(
    "date_to_check",
    [
        datetime(1, 1, 1, 0, 0, tzinfo=timezone(timedelta(hours=1))),  # Before 0001-01-01 in UTC.
        datetime(9999, 12, 31, 23, 59, tzinfo=timezone(timedelta(hours=-1))),  # After 9999-12-31 in UTC.
    ],
)
def test_time_range_handles_timestamps_at_datetime_limits(date_to_check: datetime) -> None:
    assert not TimeRange(start=PREVIOUS_RUN, end=THIS_RUN).is_within_range(date_to_check)
