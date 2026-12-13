"""
calendar_utils.py
==================
Date-range helpers for deciding exactly which days to download.

The FX / spot-metals market runs roughly from Sunday ~21:00 UTC to
Friday ~21:00 UTC. That means:

  * **Saturday** is essentially always empty -- Dukascopy returns a
    zero-byte file. Skipping Saturdays removes ~14% of all requests for
    no loss of data.
  * **Sunday** is *not* empty: the market reopens on Sunday evening UTC,
    so Sunday files contain the first few hours of the new trading week.
    Sunday must therefore always be downloaded.

`iter_download_days` applies that rule (configurably) and also clamps the
requested range to the instrument's actual data availability, so you
can't accidentally request years of guaranteed-empty files from before
the instrument existed on the feed.
"""

from __future__ import annotations

from datetime import date, timedelta
from typing import Iterator, List, Optional

SATURDAY = 5  # date.weekday(): Monday == 0 ... Sunday == 6


def iter_days(start: date, end: date) -> Iterator[date]:
    """
    Yield every calendar day from `start` to `end`, inclusive.

    Parameters
    ----------
    start, end:
        Inclusive bounds. If `end` is before `start`, nothing is yielded.
    """
    current = start
    while current <= end:
        yield current
        current += timedelta(days=1)


def iter_download_days(
    start: date,
    end: date,
    skip_weekends: bool = True,
    availability_start: Optional[date] = None,
    availability_end: Optional[date] = None,
) -> Iterator[date]:
    """
    Yield the days that should actually be requested from Dukascopy.

    Applies two filters:

      1. **Availability clamping.** Days before `availability_start` or
         after `availability_end` are skipped, since no data can exist
         for them.
      2. **Saturday skipping** (when `skip_weekends` is True). Sundays
         are always kept, because the trading week reopens on Sunday
         evening UTC.

    Parameters
    ----------
    start, end:
        Inclusive requested bounds.
    skip_weekends:
        If True, skip Saturdays (only).
    availability_start:
        First date the instrument has data for, e.g. 2003-05-05 for
        XAU/USD 1-minute candles.
    availability_end:
        Last date to allow, typically "yesterday" or today.

    Yields
    ------
    date
    """
    effective_start = start
    if availability_start is not None and availability_start > effective_start:
        effective_start = availability_start

    effective_end = end
    if availability_end is not None and availability_end < effective_end:
        effective_end = availability_end

    for day in iter_days(effective_start, effective_end):
        if skip_weekends and day.weekday() == SATURDAY:
            continue
        yield day


def download_days(
    start: date,
    end: date,
    skip_weekends: bool = True,
    availability_start: Optional[date] = None,
    availability_end: Optional[date] = None,
) -> List[date]:
    """List form of :func:`iter_download_days`."""
    return list(
        iter_download_days(
            start=start,
            end=end,
            skip_weekends=skip_weekends,
            availability_start=availability_start,
            availability_end=availability_end,
        )
    )


def year_bounds(year: int) -> tuple[date, date]:
    """Return the (first, last) calendar day of `year`."""
    return date(year, 1, 1), date(year, 12, 31)


def group_days_by_year(days: List[date]) -> dict[int, List[date]]:
    """
    Group a list of days into a dict keyed by year, preserving order.

    Used by the compile step, which writes one output file per year.
    """
    grouped: dict[int, List[date]] = {}
    for day in days:
        grouped.setdefault(day.year, []).append(day)
    return grouped
