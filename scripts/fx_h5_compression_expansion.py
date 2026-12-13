"""FX_H5 -- EUR/USD volatility compression -> expansion (magnitude, not
direction). See reports/RESEARCH_LEDGER.md for the full pre-registered
mechanism and falsification criterion. Discovery-phase screen (RESEARCH_RULES.md
Sec 58), budget-free. Explicitly Question A (magnitude) only, per Sec
24/76/101 -- makes no directional claim and must never be restated as
one.

No session/timezone arithmetic at all (a rolling-window-only
construction), by deliberate choice while the session-boundary lesson
from FX_H1 stays front of mind.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
import pandas as pd

from engine.corpus import load_range
from engine.features.significance import block_bootstrap_difference

WINDOW_HOURS = 4
WINDOW_MIN = WINDOW_HOURS * 60
ZSCORE_TRAILING_DAYS = 20
EXTREME_DECILE = 0.10  # bottom decile = compression
BLOCK_SIZE = 6  # ~1 trading day of non-overlapping 4h blocks


def build_signal(m1: pd.DataFrame) -> pd.DataFrame:
    # NON-OVERLAPPING 4-hour bars, deliberately -- evaluating a 240-minute rolling window every
    # single minute (the original draft of this script) would make adjacent observations almost
    # perfectly correlated (each pair of consecutive minutes shares 239 of 240 minutes of both
    # its own trailing window AND its own forward-looking target), silently violating Sec 60's
    # own "independent bets, not every minute" discipline no matter what block size is chosen
    # afterward. Resampling to non-overlapping WINDOW_HOURS blocks first gives genuinely
    # (much more nearly) independent observations before any significance test is run.
    bars = m1.resample(f"{WINDOW_HOURS}h", label="right", closed="left").agg(
        high=("high", "max"), low=("low", "min"),
    ).dropna()
    bars["range"] = bars["high"] - bars["low"]

    z_window = ZSCORE_TRAILING_DAYS * (24 // WINDOW_HOURS)
    roll_mean = bars["range"].rolling(z_window, min_periods=z_window).mean().shift(1)
    roll_std = bars["range"].rolling(z_window, min_periods=z_window).std().shift(1)
    bars["range_z"] = (bars["range"] - roll_mean) / roll_std
    bars["fwd_range"] = bars["range"].shift(-1)  # the NEXT non-overlapping 4h block's own range
    return bars


def run_block(df: pd.DataFrame, start: str, end: str, label: str):
    print(f"\n{'=' * 90}\n{label}\n{'=' * 90}")
    block = df[(df.index >= pd.Timestamp(start, tz="UTC")) & (df.index <= pd.Timestamp(end, tz="UTC"))]
    valid = block.dropna(subset=["range_z", "fwd_range"])
    threshold = valid["range_z"].quantile(EXTREME_DECILE)

    compressed = valid.loc[valid["range_z"] <= threshold, "fwd_range"]
    others = valid.loc[valid["range_z"] > threshold, "fwd_range"]
    print(f"  n compression events: {len(compressed):,}, n other bars: {len(others):,}")
    print(f"  mean fwd_range | compression = {compressed.mean():.6f}, mean fwd_range | other = {others.mean():.6f}")

    res = block_bootstrap_difference(compressed.tolist(), others.tolist(), block_size_a=BLOCK_SIZE,
                                      block_size_b=BLOCK_SIZE, n_bootstrap=3000, seed=0)
    sig = "SIGNIFICANT" if res.p_value < 0.05 else "not significant"
    lean = "COMPRESSION PREDICTS LARGER forward range (confirms)" if res.point_estimate > 0 else \
           "compression predicts SMALLER forward range (contradicts)"
    print(f"  difference (compression - other): {res.point_estimate:+.6f}, p={res.p_value:.4f} [{sig}] ({lean})")


def main(start: str, end: str, dev_end: str):
    print(f"Loading EUR/USD {start}..{end}...")
    m1 = load_range("EURUSD", start, end)
    bars = build_signal(m1)

    run_block(bars, start, dev_end, f"DEVELOPMENT block ({start}..{dev_end})")
    val_start = str(pd.Timestamp(dev_end) + pd.Timedelta(days=1))[:10]
    run_block(bars, val_start, end, f"VALIDATION block ({val_start}..{end})")

    print(f"\n{'=' * 90}\nDiscovery-phase conclusion (not a formal hypothesis; no variant budget consumed)")
    print("=" * 90)
    print("Question A (magnitude) only -- makes no directional claim (Sec 24/76/101).")


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--start", default="2019-01-01")
    p.add_argument("--end", default="2025-12-31")
    p.add_argument("--dev-end", default="2022-12-31")
    args = p.parse_args()
    main(args.start, args.end, args.dev_end)
