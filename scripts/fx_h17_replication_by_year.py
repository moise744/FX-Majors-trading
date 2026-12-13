"""FX_H17 -- year-by-year replication check, run given the pooled result's
own sign-consistency across both blocks and both pairs (a near-miss on
EUR/USD in both blocks, a dev-significant/validation-fading pattern on
GBP/USD) -- per this project's own established practice of checking a
close, sign-consistent candidate before drawing further conclusions
(mirroring the sibling MNQ program's own v19.21/v22.49-50 precedent).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd

from engine.corpus import load_range
from engine.features.significance import block_bootstrap_difference
from fx_h17_daily_range_persistence_probability import build_daily

BLOCK_SIZE = 3


def main(symbol: str):
    print(f"Loading {symbol} 1-minute corpus (2019-2025)...")
    m1 = load_range(symbol, "2019-01-01", "2025-12-31")
    daily = build_daily(m1)

    print(f"\nYear-by-year replication -- {symbol}\n{'=' * 90}")
    for year in range(2019, 2026):
        yr = daily[daily.index.year == year]
        if len(yr) < 60:
            print(f"  {year}: n={len(yr)}, too few obs, skipping")
            continue
        lo = yr["range_z"].quantile(1 / 3)
        hi = yr["range_z"].quantile(2 / 3)
        low_range = yr[yr["range_z"] <= lo]
        high_range = yr[yr["range_z"] >= hi]
        res = block_bootstrap_difference(
            high_range["fwd_range"].tolist(), low_range["fwd_range"].tolist(),
            block_size_a=BLOCK_SIZE, block_size_b=BLOCK_SIZE, n_bootstrap=3000, seed=0,
        )
        sig = "SIGNIFICANT" if res.p_value < 0.05 else "not significant"
        print(f"  {year}: n_high={len(high_range)}, n_low={len(low_range)}, "
              f"diff={res.point_estimate:+.6f}, p={res.p_value:.4f} [{sig}]")


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--symbol", default="EURUSD")
    args = p.parse_args()
    main(args.symbol)
