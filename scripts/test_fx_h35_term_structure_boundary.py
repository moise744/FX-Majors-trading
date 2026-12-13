"""Permanent regression test for FX_H35's own causal-alignment logic
(VIX/VXV term-structure ratio -> forward FX return), per RESEARCH_RULES.md
Sec 110's own standing habit of verifying new date/timing arithmetic
against a known boundary case before trusting it on real data --
mirrors FX_H29/FX_H33's own identical lagged-daily-series discipline.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
import pandas as pd

from fx_h35_vix_term_structure_inversion_probability import build_events, FORWARD_TRADING_DAYS


def test_build_events_entry_lands_one_day_after_the_reading_via_asof_and_buffer():
    """The reading's own effective_date (reading date + 1 calendar day)
    is attached via a BACKWARD as-of join, and the entry itself must
    then land on the NEXT FX trading day after that -- never the same
    day as the reading used, per the disclosed one-day buffer."""
    idx = pd.date_range("2024-01-01", periods=10, freq="D")
    daily = pd.DataFrame({"close": [100.0 + i for i in range(10)]}, index=idx)
    term = pd.DataFrame({
        "date": [pd.Timestamp("2024-01-02")],
        "ratio": [0.85],
    })
    term["effective_date"] = term["date"] + pd.Timedelta(days=1)  # effective 2024-01-03

    events = build_events(daily, term)
    # as-of backward join attaches this reading to every FX day >= 2024-01-03;
    # the FIRST such FX day is 2024-01-03 itself, and entry = that day's own
    # position + 1 => 2024-01-04
    assert events.index[0] == pd.Timestamp("2024-01-04"), \
        "entry must land one trading day AFTER the reading's own already-buffered effective_date"


def test_build_events_forward_return_measured_from_entry_not_the_reading_day():
    idx = pd.date_range("2024-01-01", periods=10, freq="D")
    closes = [100, 101, 102, 103, 104, 105, 106, 107, 108, 109]
    daily = pd.DataFrame({"close": closes}, index=idx)
    term = pd.DataFrame({
        "date": [pd.Timestamp("2024-01-02")],
        "ratio": [0.85],
    })
    term["effective_date"] = term["date"] + pd.Timedelta(days=1)

    events = build_events(daily, term)
    # entry_date = 2024-01-04 (idx 3, close=103)
    expected_1d = np.log(104 / 103)
    assert abs(events["fwd_1d"].iloc[0] - expected_1d) < 1e-12
    expected_5d = np.log(108 / 103)
    assert abs(events["fwd_5d"].iloc[0] - expected_5d) < 1e-12


def test_build_events_drops_readings_past_the_end_of_price_history():
    idx = pd.date_range("2024-01-01", periods=5, freq="D")
    daily = pd.DataFrame({"close": [100.0] * 5}, index=idx)
    term = pd.DataFrame({
        "date": [pd.Timestamp("2024-01-20")],  # far past the price data
        "ratio": [0.85],
    })
    term["effective_date"] = term["date"] + pd.Timedelta(days=1)

    events = build_events(daily, term)
    assert len(events) == 0, "a reading whose entry would fall after all available price history must be dropped, not crash"


def test_build_events_empty_term_returns_properly_columned_empty_frame():
    idx = pd.date_range("2024-01-01", periods=5, freq="D")
    daily = pd.DataFrame({"close": [100.0] * 5}, index=idx)
    term = pd.DataFrame({"date": [], "ratio": [], "effective_date": []})

    events = build_events(daily, term)
    assert len(events) == 0
    assert "ratio" in events.columns
    for h in FORWARD_TRADING_DAYS:
        assert f"fwd_{h}d" in events.columns
    events.drop_duplicates(subset=None)  # must not raise
