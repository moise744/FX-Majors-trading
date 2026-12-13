"""Regression test for FX_H4's own prior-day boundary logic, written and
run BEFORE the construction is ever trusted on real data -- applying
FX_H1's own hard lesson (verify boundary arithmetic with a synthetic
trace test first, not after a surprising result appears).

Checks: (1) `prior_hi`/`prior_lo` for any given UTC day exactly equal
the true high/low of the PRECEDING UTC day, never the same day or a
later one (no lookahead); (2) failed vs. held breakout classification
matches manually-constructed cases exactly; (3) only one event per
(day, direction) is ever flagged.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
import pandas as pd

from fx_h4_prior_day_breakout_acceptance_rejection import build_prior_day_levels, find_events


def test_prior_day_levels_no_lookahead():
    idx = pd.date_range("2024-03-10", "2024-03-13", freq="1h", tz="UTC")
    # Day 1 (03-10): prices 1.00-1.10. Day 2 (03-11): prices 1.20-1.30. Day 3 (03-12): flat 1.50.
    price = []
    for ts in idx:
        if ts.date() == pd.Timestamp("2024-03-10").date():
            price.append(1.00 + 0.10 * (ts.hour / 23))
        elif ts.date() == pd.Timestamp("2024-03-11").date():
            price.append(1.20 + 0.10 * (ts.hour / 23))
        else:
            price.append(1.50)
    df = pd.DataFrame({"open": price, "high": price, "low": price, "close": price, "volume": 1.0}, index=idx)
    labeled = build_prior_day_levels(df)

    day2 = labeled[labeled["utc_date"] == pd.Timestamp("2024-03-11").date()]
    assert np.isclose(day2["prior_hi"].iloc[0], 1.10), f"day2 prior_hi should be day1's own high (1.10), got {day2['prior_hi'].iloc[0]}"
    assert np.isclose(day2["prior_lo"].iloc[0], 1.00), f"day2 prior_lo should be day1's own low (1.00), got {day2['prior_lo'].iloc[0]}"

    day3 = labeled[labeled["utc_date"] == pd.Timestamp("2024-03-12").date()]
    assert np.isclose(day3["prior_hi"].iloc[0], 1.30), f"day3 prior_hi should be day2's own high (1.30), got {day3['prior_hi'].iloc[0]}"
    assert np.isclose(day3["prior_lo"].iloc[0], 1.20), f"day3 prior_lo should be day2's own low (1.20), got {day3['prior_lo'].iloc[0]}"

    day1 = labeled[labeled["utc_date"] == pd.Timestamp("2024-03-10").date()]
    assert day1["prior_hi"].isna().all(), "day1 has no prior day in this window -- prior_hi must be NaN, not leak from a later day"
    print("PASS: prior_hi/prior_lo always reference the immediately preceding day, never today or later.")


def test_failed_breakout_classification_and_no_refire():
    idx = pd.date_range("2024-03-11 00:00", "2024-03-11 03:00", freq="1min", tz="UTC")
    df = pd.DataFrame(index=idx)
    df["open"] = df["high"] = df["low"] = df["close"] = 1.20
    df["volume"] = 1.0
    df["prior_hi"] = 1.10
    df["prior_lo"] = 1.00
    df["utc_date"] = df.index.date

    # Bar 0: pierces above prior_hi intrabar (high=1.15) but closes back inside (close=1.08) -> FAILED breakout up.
    df.loc[idx[0], ["high", "close"]] = [1.15, 1.08]
    # Bar 1: ALSO pierces above prior_hi (high=1.16) and even closes beyond it -- but the day's own
    # up-direction "first pierce" slot was already consumed by bar 0 (by design: mutually exclusive
    # per day/direction, first qualifying bar only), so this must NOT fire as a second event.
    df.loc[idx[1], ["high", "close"]] = [1.16, 1.16]

    marked = find_events(df)
    assert marked["event_type"].iloc[0] == 1 and marked["event_dir"].iloc[0] == 1, "bar 0 should be a FAILED up-breakout"
    assert marked["event_type"].iloc[1] == 0, "bar 1 must not re-fire -- the day's own up-direction slot is already used"
    print("PASS: failed breakout classified correctly, and a same-day, same-direction re-pierce does not re-fire.")


def test_held_breakout_classification():
    idx = pd.date_range("2024-03-12 00:00", "2024-03-12 03:00", freq="1min", tz="UTC")
    df = pd.DataFrame(index=idx)
    df["open"] = df["high"] = df["low"] = df["close"] = 1.20
    df["volume"] = 1.0
    df["prior_hi"] = 1.10
    df["prior_lo"] = 1.00
    df["utc_date"] = df.index.date

    # Bar 0: pierces above prior_hi AND closes beyond it -> HELD breakout up, on a fresh day.
    df.loc[idx[0], ["high", "close"]] = [1.16, 1.16]

    marked = find_events(df)
    assert marked["event_type"].iloc[0] == 2 and marked["event_dir"].iloc[0] == 1, "bar 0 should be a HELD up-breakout"
    print("PASS: held breakout classified correctly on its own separate day.")


if __name__ == "__main__":
    test_prior_day_levels_no_lookahead()
    test_failed_breakout_classification_and_no_refire()
    test_held_breakout_classification()
    print("\nAll FX_H4 boundary regression checks passed.")
