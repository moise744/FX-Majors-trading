"""FX_H11 -- day-of-week directional bias on EUR/USD and GBP/USD: does
any individual weekday's own full-day return show P(up) meaningfully
different from 50%?

Genuinely fresh mechanism family (calendar effects), never tested in
this program before (FX_H1-H10 are all session-transition, extreme
-move, prior-day-level, volatility, or plain lag-1/session-alignment
constructions -- none condition on day-of-week). Mirrors the sibling
MNQ program's own already-tested day-of-week screen (a real, 6/6-year
-consistent Monday lean that traced substantially to a single unusual
year, MARGINAL) as an independent, freshly-built FX test -- no
assumption any prior-instrument result transfers.

Reuses the identical daily-bar construction from FX_H9 (UTC-calendar-day
open-to-close return, thin-day filter). **A genuine boundary bug caught
and fixed before trusting any result, directly applying this project's
own standing FX_H1 lesson**: `engine/features/sessions.py`'s own
`day_of_week()` converts a UTC timestamp to a LOCAL (e.g. America/
New_York) wall-clock day name -- appropriate for a session-local "day"
boundary, but FX_H9's own daily bars are aggregated on the UTC calendar
date, not a session-local date. Converting UTC midnight to NY time lands
on the PREVIOUS NY calendar day for most of the day (NY midnight UTC is
~19:00-20:00 the prior NY-local day), which would silently mislabel
every single day's own weekday by one. The fix: since the aggregation
boundary IS the UTC calendar day, the weekday label is read directly
from that same UTC date (`daily.index.day_name()`), with no timezone
conversion at all -- the two must use the identical boundary convention
or the label is simply wrong, not merely differently-defined.

Primary output: for each weekday, P(that day's own return > 0) tested
against a null of 0.5 via block-bootstrap on the centered binary sign
indicator (this project's own block_bootstrap_mean tests against zero
only -- shift by -0.5 first). Mean signed return reported alongside as
effect-size context. No CONTINUATION/REVERSAL mechanism applies here --
this is a pure calendar-seasonality question, tested with equal
seriousness across all 5 weekdays, no day assumed special in advance.

Discovery-phase screen (RESEARCH_RULES.md Sec 58) -- NOT a formal pre-registered
hypothesis, no variant budget consumed. Development 2019-2022,
validation 2023-2025, on both EUR/USD and GBP/USD independently.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
import pandas as pd

from engine.corpus import load_range
from engine.features.significance import block_bootstrap_mean
from fx_h9_daily_lag1_return_probability import build_daily

DEV_START, DEV_END = "2019-01-01", "2022-12-31"
VAL_START, VAL_END = "2023-01-01", "2025-12-31"
BLOCK_SIZE = 5
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]


def add_weekday(daily: pd.DataFrame) -> pd.DataFrame:
    daily = daily.copy()
    # daily.index is already the UTC calendar date used to aggregate each bar (from FX_H9's own
    # build_daily) -- read the weekday directly from that SAME boundary, no timezone conversion,
    # per the boundary-mismatch bug caught and fixed above.
    daily["weekday"] = daily.index.day_name()
    daily["up"] = (daily["day_ret"] > 0).astype(int)
    return daily


def run_block(daily: pd.DataFrame, start: str, end: str, label: str):
    print(f"\n{'=' * 90}\n{label}\n{'=' * 90}")
    block = daily[(daily.index >= pd.Timestamp(start)) & (daily.index <= pd.Timestamp(end))]
    for wd in WEEKDAYS:
        sub = block[block["weekday"] == wd]
        if len(sub) < 30:
            print(f"  {wd}: too few obs, skipping")
            continue
        centered_up = (sub["up"] - 0.5).tolist()
        res = block_bootstrap_mean(centered_up, block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
        p_up = res.point_estimate + 0.5
        ret_res = block_bootstrap_mean(sub["day_ret"].tolist(), block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
        sig = "SIGNIFICANT" if res.p_value < 0.05 else "not significant"
        print(f"  {wd}: n={len(sub)}, P(up)={p_up:.3f}, p(vs 0.5)={res.p_value:.4f} [{sig}], "
              f"mean return={ret_res.point_estimate:+.6f} (p={ret_res.p_value:.4f})")


def run_year_check(daily: pd.DataFrame, weekday: str, years: list[int]):
    print(f"\n{'=' * 90}\nYear-by-year: P({weekday} up)\n{'=' * 90}")
    for year in years:
        sub = daily[(daily.index >= pd.Timestamp(f"{year}-01-01")) & (daily.index <= pd.Timestamp(f"{year}-12-31"))
                    & (daily["weekday"] == weekday)]
        if len(sub) < 20:
            print(f"  {year}: too few obs, skipping")
            continue
        centered_up = (sub["up"] - 0.5).tolist()
        res = block_bootstrap_mean(centered_up, block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
        p_up = res.point_estimate + 0.5
        sig = "SIGNIFICANT" if res.p_value < 0.05 else "not significant"
        print(f"  {year}: n={len(sub)}, P(up)={p_up:.3f}, p={res.p_value:.4f} [{sig}]")


def main(symbol: str):
    print(f"Loading {symbol} 1-minute corpus (2019-2025)...")
    m1 = load_range(symbol, "2019-01-01", "2025-12-31")

    print("Building daily panel with weekday labels...")
    daily = build_daily(m1)
    daily = add_weekday(daily)
    print(f"Total usable trading days: {len(daily):,}")

    run_block(daily, DEV_START, DEV_END, f"DEVELOPMENT block ({DEV_START}..{DEV_END}) -- {symbol}")
    run_block(daily, VAL_START, VAL_END, f"VALIDATION block ({VAL_START}..{VAL_END}) -- {symbol}")

    print(f"\n{'=' * 90}\nDiscovery-phase conclusion (not a formal hypothesis; no variant budget consumed)")
    print("=" * 90)


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--symbol", default="EURUSD")
    args = p.parse_args()
    main(args.symbol)
