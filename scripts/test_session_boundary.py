"""Regression test for the Asian-range/London-session date-boundary bug
found and fixed while running FX_H1 (reports/RESEARCH_LEDGER.md). Ensures
each London trading session is matched to the Asian session that
chronologically PRECEDES it, never one that overlaps or follows it --
across both a winter (GMT) and summer (BST) London date, since the bug's
own manifestation differed between the two.

Run directly: `python scripts/test_session_boundary.py`
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd

from engine.features.sessions import to_local_time
from fx_h1_eurusd_asian_range_london_breakout import build_labeled, find_breakouts


def _traced_frame(start: str, end: str) -> pd.DataFrame:
    idx = pd.date_range(start, end, freq="1min", tz="UTC")
    df = pd.DataFrame(index=idx)
    tokyo_day = to_local_time(idx, "Asia/Tokyo").day
    df["open"] = df["high"] = df["low"] = df["close"] = tokyo_day.astype(float)
    df["volume"] = 1.0
    return df


def check(start: str, end: str, label: str) -> None:
    df = _traced_frame(start, end)
    labeled = build_labeled(df)
    marked = find_breakouts(labeled)
    result = marked[marked["is_london"]].groupby("london_date")[["asian_hi", "asian_lo"]].first().dropna()

    failures = []
    for london_date, row in result.iterrows():
        expected_tokyo_day = london_date.day if hasattr(london_date, "day") else pd.Timestamp(london_date).day
        if row["asian_hi"] != expected_tokyo_day or row["asian_lo"] != expected_tokyo_day:
            failures.append((london_date, row["asian_hi"], row["asian_lo"], expected_tokyo_day))

    if failures:
        print(f"FAIL [{label}]: {len(failures)} mismatched day(s), e.g. {failures[0]}")
        raise SystemExit(1)
    print(f"PASS [{label}]: {len(result)} London sessions all matched to their own chronologically "
          f"preceding Asian session (tested {start}..{end}).")


if __name__ == "__main__":
    # Winter (GMT, London = UTC+0) -- the case that most clearly exposed the original off-by-one bug.
    check("2024-01-13", "2024-01-17 12:00", "winter/GMT")
    # Summer (BST, London = UTC+1) -- the case where a naive '+1 day' fix would still have failed,
    # since the tail of the Asian session already rolls onto the SAME London date during BST.
    check("2024-07-13", "2024-07-17 12:00", "summer/BST")
    print("\nAll session-boundary regression checks passed.")
