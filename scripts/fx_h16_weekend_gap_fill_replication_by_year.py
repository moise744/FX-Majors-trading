"""FX_H16 -- deliberate year-by-year replication check on EUR/USD's own
pooled result, triggered because the pooled two-block result hit the
dev-insignificant/validation-significant same-sign asymmetry RESEARCH_RULES.md
Sec 89 (mirroring the sibling MNQ program's own v19.30 placebo-
diagnostic calibration) flags as suspicious -- a single such asymmetry
is close to what pure multiple-testing chance alone can produce across
six independent yearly checks at alpha=0.05 (~26.5%), so no conclusion
is drawn from the pooled validation-block "SIGNIFICANT" reading alone
until checked here first.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd

from engine.corpus import load_range
from engine.features.significance import block_bootstrap_mean
from fx_h12_prior_week_level_breakout_probability import build_daily_ohlc
from fx_h16_weekend_gap_fill_probability import build_weekend_gaps

BLOCK_SIZE = 3


def main(symbol: str, horizon: int):
    print(f"Loading {symbol} 1-minute corpus (2019-2025)...")
    m1 = load_range(symbol, "2019-01-01", "2025-12-31")
    daily = build_daily_ohlc(m1)
    events = build_weekend_gaps(daily)

    print(f"\nYear-by-year replication -- {symbol}, {horizon}d horizon\n{'=' * 90}")
    for year in range(2019, 2026):
        yr = events[(events.index.year == year)]
        if len(yr) < 15:
            print(f"  {year}: n={len(yr)}, too few obs, skipping")
            continue
        fwd_signed = yr[f"fwd_{horizon}d"] * yr["direction"]
        match_extend = (fwd_signed > 0).astype(int)
        centered_match = (match_extend - 0.5).tolist()
        res = block_bootstrap_mean(centered_match, block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
        p_extend = res.point_estimate + 0.5
        sig = "SIGNIFICANT" if res.p_value < 0.05 else "not significant"
        print(f"  {year}: n={len(yr)}, P(EXTEND)={p_extend:.3f}, p={res.p_value:.4f} [{sig}]")


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--symbol", default="EURUSD")
    p.add_argument("--horizon", type=int, default=1)
    args = p.parse_args()
    main(args.symbol, args.horizon)
