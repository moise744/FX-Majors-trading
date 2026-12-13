"""FX_H17 -- EUR/USD and GBP/USD daily realized-range persistence: does
today's own UTC-day range predict the immediately FOLLOWING trading day's
own range (1-day-ahead horizon)?

Genuinely fresh mechanism, distinct from every prior FX_H1-H16 screen and
specifically from the two already-closed volatility screens on this
program's own record: FX_H5 tested the immediately-following NON-
OVERLAPPING 4-HOUR block (decisively confirmed persistence, REJECTED for
its own originally-proposed mean-reversion framing); FX_H6 tested the
mean daily range over the following 5 TRADING DAYS (a materially longer
horizon, NULL for genuine mean-reversion). Neither tested the single
immediately-following FULL TRADING DAY -- the natural daily-resolution
analogue of FX_H5's own 4-hour finding, and the direct FX counterpart of
the sibling MNQ program's own already-validated daily-range-persistence
magnitude classifier (v22.379, PROMISING/EXPLORATORY, 6/6-year
replication) -- no assumption that result transfers, tested fresh here.

Reuses FX_H12's own `build_daily_ohlc()` verbatim (UTC-calendar-day,
thin-day filter) -- no new date/session-boundary arithmetic introduced,
so no new synthetic boundary test is required for this specific screen.

Mechanism (reasonable hypothesis, both directions tested, no direction
forced -- Question A/magnitude only, per this project's own §101
discipline already applied at FX_H5/H6): PERSISTENCE (a quiet day
reflects a temporarily calm participation/news regime that does not
instantly reverse -- consistent with FX_H5's own already-decisive 4-hour
finding, extended to a full day) vs. MEAN-REVERSION (a full trading day
is long enough for a quiet or turbulent regime to have already begun
reverting, consistent with FX_H6's own near-miss compression lean) --
both outcomes genuinely informative, neither assumed.

Primary output: mean forward-day range compared between HIGH-range and
LOW-range terciles (today's own range, causally z-scored against a
trailing 20-day window) via a block-bootstrap difference-of-means test.
Development 2019-2022, validation 2023-2025, EUR/USD and GBP/USD
independently. Question A (magnitude) only -- makes no directional claim.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
import pandas as pd

from engine.corpus import load_range
from engine.features.significance import block_bootstrap_difference
from fx_h12_prior_week_level_breakout_probability import build_daily_ohlc

DEV_START, DEV_END = "2019-01-01", "2022-12-31"
VAL_START, VAL_END = "2023-01-01", "2025-12-31"
BLOCK_SIZE = 5
ZSCORE_WINDOW = 20


def build_daily(m1: pd.DataFrame) -> pd.DataFrame:
    daily = build_daily_ohlc(m1)
    daily["range"] = daily["high"] - daily["low"]
    # causal: trailing window shifted by 1 so today's own range never enters its own z-score
    roll_mean = daily["range"].shift(1).rolling(ZSCORE_WINDOW).mean()
    roll_std = daily["range"].shift(1).rolling(ZSCORE_WINDOW).std()
    daily["range_z"] = (daily["range"] - roll_mean) / roll_std
    daily["fwd_range"] = daily["range"].shift(-1)  # the immediately following trading day's own range
    return daily.dropna(subset=["range_z", "fwd_range"])


def run_block(daily: pd.DataFrame, start: str, end: str, label: str):
    print(f"\n{'=' * 90}\n{label}\n{'=' * 90}")
    block = daily[(daily.index >= pd.Timestamp(start)) & (daily.index <= pd.Timestamp(end))]
    if len(block) < 45:
        print("  too few obs, skipping")
        return
    lo = block["range_z"].quantile(1 / 3)
    hi = block["range_z"].quantile(2 / 3)
    low_range = block[block["range_z"] <= lo]
    high_range = block[block["range_z"] >= hi]

    res = block_bootstrap_difference(
        high_range["fwd_range"].tolist(), low_range["fwd_range"].tolist(),
        block_size_a=BLOCK_SIZE, block_size_b=BLOCK_SIZE, n_bootstrap=3000, seed=0,
    )
    sig = "SIGNIFICANT" if res.p_value < 0.05 else "not significant"
    print(f"  n HIGH-range={len(high_range):,}, n LOW-range={len(low_range):,}")
    print(f"  mean fwd range | HIGH={high_range['fwd_range'].mean():.6f}, "
          f"mean fwd range | LOW={low_range['fwd_range'].mean():.6f}")
    print(f"  diff (HIGH-LOW)={res.point_estimate:+.6f}, p={res.p_value:.4f} [{sig}] "
          f"(positive diff = persistence, negative = mean-reversion)")


def main(symbol: str):
    print(f"Loading {symbol} 1-minute corpus (2019-2025)...")
    m1 = load_range(symbol, "2019-01-01", "2025-12-31")
    daily = build_daily(m1)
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
