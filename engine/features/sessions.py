"""Session and timezone utilities for the FX Advanced Intraday Edge
Discovery Program. Built fresh for this project (RESEARCH_RULES.md Sec 108/110 --
this project is self-contained, not a dependency on any other project).

Uses real, DST-aware timezone conversion (Python's zoneinfo via pandas
tz_convert) rather than a fixed UTC offset -- RESEARCH_RULES.md Sec 54's own data-
quality discipline explicitly calls out daylight-saving transitions as a
standing risk for FX timestamp handling.

Session windows below are standard, widely-cited FX trading-session
conventions (Tokyo/Asian, London, New York) -- RESEARCH_RULES.md Sec 108's own
engineering-judgment framing applies: these are a reasonable, explicitly-
stated starting definition, not a validated finding. Any hypothesis whose
own result depends on the exact boundary chosen should treat that boundary
as a stated, frozen parameter (Sec 87), and its own robustness to nearby
boundaries should be checked (Sec 64/97) before the result is trusted.
"""
from __future__ import annotations

import pandas as pd


def to_local_time(index_utc: pd.DatetimeIndex, tz: str) -> pd.DatetimeIndex:
    """Converts a UTC-tz-aware DatetimeIndex to local wall-clock time in
    `tz`, DST-aware."""
    if index_utc.tz is None:
        raise ValueError("Index must be tz-aware (UTC) -- localize before calling this.")
    return index_utc.tz_convert(tz)


def session_label(index_utc: pd.DatetimeIndex) -> pd.Series:
    """Assigns one of {'tokyo', 'london', 'new_york', 'off_hours'} to
    each UTC timestamp, based on local wall-clock time in the relevant
    session's own timezone. Overlap hours (e.g. London/NY overlap) are
    assigned to the LATER session in this simple scheme -- a stated,
    documented convention (matching the precedent already used and
    disclosed on a sibling metals/futures research program), not a
    hidden default. A hypothesis needing explicit overlap-window
    treatment should build it separately rather than assume this label
    captures it."""
    tokyo_local = to_local_time(index_utc, "Asia/Tokyo")
    london_local = to_local_time(index_utc, "Europe/London")
    ny_local = to_local_time(index_utc, "America/New_York")

    is_tokyo = tokyo_local.hour.to_series(index=index_utc).between(0, 8)
    is_london = london_local.hour.to_series(index=index_utc).between(8, 16)
    is_ny = ny_local.hour.to_series(index=index_utc).between(8, 16)

    label = pd.Series("off_hours", index=index_utc)
    label[is_tokyo.to_numpy()] = "tokyo"
    label[is_london.to_numpy()] = "london"
    label[is_ny.to_numpy()] = "new_york"  # NY last -> wins the London/NY overlap, per the stated convention
    return label


def london_ny_overlap(index_utc: pd.DatetimeIndex) -> pd.Series:
    """True during the explicit London/New York overlap window (London
    local 13:00-16:00, the classic highest-liquidity FX window) -- a
    dedicated flag, since `session_label` above resolves that overlap
    to 'new_york' by convention and does not expose it directly."""
    london_local = to_local_time(index_utc, "Europe/London")
    hour = london_local.hour.to_series(index=index_utc)
    return hour.between(13, 15)


def day_of_week(index_utc: pd.DatetimeIndex, tz: str = "America/New_York") -> pd.Series:
    """Day-of-week name in the given session timezone (default New York,
    DST-aware) -- a day-of-week claim should use the timezone a trader
    would actually experience as 'the day', not a raw UTC calendar date."""
    local = to_local_time(index_utc, tz)
    return pd.Series(local.day_name(), index=index_utc)
