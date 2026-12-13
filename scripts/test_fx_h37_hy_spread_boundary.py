"""Permanent regression test for FX_H37's own causal-alignment logic
(HY credit-spread change -> forward FX return), per RESEARCH_RULES.md Sec 110's
own standing habit of verifying new date/timing arithmetic against a
known boundary case before trusting it on real data -- mirrors
FX_H29/FX_H33/FX_H35's own identical lagged-daily-series discipline.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
import pandas as pd

from fx_h37_hy_credit_spread_change_probability import build_events, FORWARD_TRADING_DAYS


def test_build_events_entry_lands_one_trading_day_after_the_asof_reading():
    idx = pd.date_range("2024-01-01", periods=10, freq="D")
    daily = pd.DataFrame({"close": [100.0 + i for i in range(10)]}, index=idx)
    hy = pd.DataFrame({"date": [pd.Timestamp("2024-01-03")], "spread_chg": [0.05]})

    events = build_events(daily, hy)
    # backward as-of attaches this reading to every FX day >= 2024-01-03;
    # first such day is 2024-01-03 itself, entry = that day's own pos + 1 => 2024-01-04
    assert events.index[0] == pd.Timestamp("2024-01-04")


def test_build_events_forward_return_measured_from_entry():
    idx = pd.date_range("2024-01-01", periods=10, freq="D")
    closes = [100, 101, 102, 103, 104, 105, 106, 107, 108, 109]
    daily = pd.DataFrame({"close": closes}, index=idx)
    hy = pd.DataFrame({"date": [pd.Timestamp("2024-01-03")], "spread_chg": [0.05]})

    events = build_events(daily, hy)
    # entry_date = 2024-01-04 (idx 3, close=103)
    expected_1d = np.log(104 / 103)
    assert abs(events["fwd_1d"].iloc[0] - expected_1d) < 1e-12
    expected_5d = np.log(108 / 103)
    assert abs(events["fwd_5d"].iloc[0] - expected_5d) < 1e-12


def test_build_events_drops_readings_past_the_end_of_price_history():
    idx = pd.date_range("2024-01-01", periods=5, freq="D")
    daily = pd.DataFrame({"close": [100.0] * 5}, index=idx)
    hy = pd.DataFrame({"date": [pd.Timestamp("2024-01-20")], "spread_chg": [0.05]})

    events = build_events(daily, hy)
    assert len(events) == 0


def test_build_events_empty_hy_returns_properly_columned_empty_frame():
    idx = pd.date_range("2024-01-01", periods=5, freq="D")
    daily = pd.DataFrame({"close": [100.0] * 5}, index=idx)
    hy = pd.DataFrame({"date": [], "spread_chg": []})

    events = build_events(daily, hy)
    assert len(events) == 0
    assert "spread_chg" in events.columns
    for h in FORWARD_TRADING_DAYS:
        assert f"fwd_{h}d" in events.columns
    events.drop_duplicates(subset=None)  # must not raise
