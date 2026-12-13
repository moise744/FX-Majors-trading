"""FX_H6 -- EUR/USD volatility mean-reversion at a multi-day horizon.
Direct, distinct follow-up to FX_H5 (which confirmed short-horizon
persistence, the opposite of what FX_H6 tests here) -- see
reports/RESEARCH_LEDGER.md for the full pre-registered mechanism.
Discovery-phase screen (RESEARCH_RULES.md Sec 58), budget-free, Question A
(magnitude) only.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
import pandas as pd

from engine.corpus import load_range
from engine.features.significance import block_bootstrap_difference

ZSCORE_TRAILING_DAYS = 20
EXTREME_DECILE = 0.10
FORWARD_DAYS = 5
BLOCK_SIZE = 5


def build_signal(m1: pd.DataFrame) -> pd.DataFrame:
    daily = m1.resample("1D").agg(high=("high", "max"), low=("low", "min")).dropna()
    daily["range"] = daily["high"] - daily["low"]

    roll_mean = daily["range"].rolling(ZSCORE_TRAILING_DAYS, min_periods=ZSCORE_TRAILING_DAYS).mean().shift(1)
    roll_std = daily["range"].rolling(ZSCORE_TRAILING_DAYS, min_periods=ZSCORE_TRAILING_DAYS).std().shift(1)
    daily["range_z"] = (daily["range"] - roll_mean) / roll_std

    # Forward mean daily range over the NEXT FORWARD_DAYS days (non-overlapping with today).
    daily["fwd_range"] = daily["range"].shift(-1).rolling(FORWARD_DAYS, min_periods=FORWARD_DAYS).mean().shift(-(FORWARD_DAYS - 1))
    return daily


def run_block(daily: pd.DataFrame, start: str, end: str, label: str):
    print(f"\n{'=' * 90}\n{label}\n{'=' * 90}")
    block = daily[(daily.index >= pd.Timestamp(start, tz="UTC")) & (daily.index <= pd.Timestamp(end, tz="UTC"))]
    valid = block.dropna(subset=["range_z", "fwd_range"])
    lo_thresh = valid["range_z"].quantile(EXTREME_DECILE)
    hi_thresh = valid["range_z"].quantile(1 - EXTREME_DECILE)

    for name, mask in [("COMPRESSION (bottom decile)", valid["range_z"] <= lo_thresh),
                        ("EXPANSION (top decile)", valid["range_z"] >= hi_thresh)]:
        events = valid.loc[mask, "fwd_range"]
        others = valid.loc[~mask, "fwd_range"]
        res = block_bootstrap_difference(events.tolist(), others.tolist(), block_size_a=BLOCK_SIZE,
                                          block_size_b=BLOCK_SIZE, n_bootstrap=3000, seed=0)
        sig = "SIGNIFICANT" if res.p_value < 0.05 else "not significant"
        print(f"  {name}: n={len(events):,}, mean_fwd_range={events.mean():.6f} vs. other={others.mean():.6f}, "
              f"diff={res.point_estimate:+.6f}, p={res.p_value:.4f} [{sig}]")


def main(start: str, end: str, dev_end: str):
    print(f"Loading EUR/USD {start}..{end}...")
    m1 = load_range("EURUSD", start, end)
    daily = build_signal(m1)

    run_block(daily, start, dev_end, f"DEVELOPMENT block ({start}..{dev_end})")
    val_start = str(pd.Timestamp(dev_end) + pd.Timedelta(days=1))[:10]
    run_block(daily, val_start, end, f"VALIDATION block ({val_start}..{end})")

    print(f"\n{'=' * 90}\nDiscovery-phase conclusion (not a formal hypothesis; no variant budget consumed)")
    print("=" * 90)
    print("Question A (magnitude) only. Both compression and expansion tested for genuine")
    print("multi-day mean-reversion, distinct from FX_H5's own already-confirmed short-horizon persistence.")


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--start", default="2019-01-01")
    p.add_argument("--end", default="2025-12-31")
    p.add_argument("--dev-end", default="2022-12-31")
    args = p.parse_args()
    main(args.start, args.end, args.dev_end)
