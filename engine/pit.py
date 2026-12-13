"""Point-in-time (PIT) helpers -- the code form of RESEARCH_RULES.md's first-known-timestamp rule (FX v4 §5).
Ported 2026-10-07 from ../MNQ-Futures-trading/engine/pit.py with its tests; FX addition: release_first_known().

Rule: a value may be used for a decision at time t only if its FIRST-KNOWN timestamp <= t.
Every non-price source should be converted to a table with columns
    ['first_known', 'value']  (first_known = tz-aware UTC timestamp)
and read ONLY through `asof()`. Constructors below give conservative first-known times for sources this project owns.
All timestamps are normalised to UTC internally (America/New_York only for session logic and reports).
"""
from __future__ import annotations

import pandas as pd

UTC = "UTC"
NY = "America/New_York"


def to_utc(ts) -> pd.Timestamp:
    """Normalise any tz-aware timestamp to UTC; refuse naive timestamps (ambiguous time zone)."""
    t = pd.Timestamp(ts)
    if t.tzinfo is None:
        raise ValueError(f"naive timestamp {t!r}: attach a time zone before comparing sources")
    return t.tz_convert(UTC)


def _first_known_utc(values) -> pd.Series:
    """Parse first-known timestamps to UTC, REFUSING naive values (a naive timestamp would silently be read as UTC,
    a multi-hour error for New York data)."""
    s = pd.Series(values)
    parsed = pd.to_datetime(s)
    if getattr(parsed.dt, "tz", None) is None:
        raise ValueError("first_known timestamps are naive: attach a time zone before building a point-in-time table")
    return parsed.dt.tz_convert(UTC)


def asof(table: pd.DataFrame, decision_ts, value_col: str = "value"):
    """Latest value whose first_known <= decision_ts; None if nothing is known yet. Never looks forward."""
    t = to_utc(decision_ts)
    fk = _first_known_utc(table["first_known"]).set_axis(table.index)
    known = fk[fk <= t]
    if known.empty:
        return None
    return table.loc[known.idxmax(), value_col]


def daily_close_first_known(dates, close_time: str = "16:15", tz: str = NY, lag_days: int = 0) -> pd.Series:
    """First-known time of a daily series stamped by calendar date and published after the close
    (e.g. FRED VIXCLS, SqueezeMetrics GEX/DIX). Conservative default: the same evening, 16:15 ET,
    plus `lag_days` if the vendor publishes later. Decisions during that session must use the prior day."""
    d = pd.to_datetime(pd.Series(dates)).dt.normalize()
    local = pd.to_datetime(d.dt.strftime("%Y-%m-%d") + " " + close_time).dt.tz_localize(tz)
    return (local + pd.Timedelta(days=lag_days)).dt.tz_convert(UTC)


def cot_first_known(report_dates) -> pd.Series:
    """CFTC Commitments of Traders: positions as of Tuesday are published Friday 15:30 ET of the same week
    (holiday weeks slip to Monday -- conservatively handled by `holiday_slip_days`). The report's 'as of'
    date is the observation date, NOT the first-known date."""
    d = pd.to_datetime(pd.Series(report_dates)).dt.normalize()
    days_to_friday = (4 - d.dt.weekday) % 7
    fri = d + pd.to_timedelta(days_to_friday, unit="D")
    return pd.to_datetime(fri.dt.strftime("%Y-%m-%d") + " 15:30").dt.tz_localize(NY).dt.tz_convert(UTC)


def edgar_first_known(acceptance_datetimes) -> pd.Series:
    """SEC EDGAR acceptanceDateTime is itself point-in-time (UTC)."""
    return pd.to_datetime(pd.Series(acceptance_datetimes), utc=True)


def assert_no_future(first_known_times, decision_ts) -> None:
    """Raise if any feature used at decision_ts was first known after it (a lookahead bug)."""
    t = to_utc(decision_ts)
    fk = _first_known_utc(first_known_times)
    bad = fk[fk > t]
    if len(bad):
        raise AssertionError(f"{len(bad)} feature value(s) first known after the decision time {t}: e.g. {bad.iloc[0]}")


def information_state(items: pd.DataFrame, decision_ts) -> pd.DataFrame:
    """Sequentially accumulated information state (RESEARCH_RULES.md §5.1): every item whose first_known <= decision_ts.
    `items` columns: 'first_known' (tz-aware), plus e.g. 'source', 'period', 'value', 'status' (preliminary/revised/final).
    A final release or a revision is just another item with its own first_known, so it can never leak into an earlier state.
    For each (source, period) the latest-known version is flagged in column 'is_latest_known'."""
    t = to_utc(decision_ts)
    fk = _first_known_utc(items["first_known"]).set_axis(items.index)
    known = items.loc[fk <= t].copy()
    known["_fk"] = fk.loc[known.index]
    keys = [c for c in ("source", "period") if c in known.columns]
    if keys and len(known):
        known["is_latest_known"] = known["_fk"] == known.groupby(keys)["_fk"].transform("max")
    else:
        known["is_latest_known"] = True   # consistent schema; with no (source, period) keys every item stands alone
    return known.drop(columns="_fk").sort_values("first_known")


RELEASE_TZ = {"USD": "America/New_York", "CAD": "America/Toronto", "EUR": "Europe/Berlin", "GBP": "Europe/London",
              "CHF": "Europe/Zurich", "JPY": "Asia/Tokyo", "AUD": "Australia/Sydney", "NZD": "Pacific/Auckland"}


def release_first_known(dates, local_time: str, currency: str | None = None, tz: str | None = None) -> pd.Series:
    """First-known time (UTC) of a scheduled release stated in its publisher's LOCAL clock time,
    e.g. UK data at 07:00 London, Japan at 08:50 Tokyo, Australia at 11:30 Sydney. Uses the local
    time zone so each country's own daylight-saving rules apply (never a fixed offset).
    Use the ACTUAL release time when it differs from the scheduled one."""
    zone = tz or RELEASE_TZ[currency]
    d = pd.to_datetime(pd.Series(dates)).dt.strftime("%Y-%m-%d")
    return pd.to_datetime(d + " " + local_time).dt.tz_localize(zone).dt.tz_convert(UTC)
