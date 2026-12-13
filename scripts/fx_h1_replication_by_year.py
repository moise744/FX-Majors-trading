"""FX_H1 year-by-year replication check, per RESEARCH_RULES.md Sec 72's own
"one-year concentration" artifact-detection warning and Sec 68's own
replication-across-time requirement. Reuses the identical frozen
construction from fx_h1_eurusd_asian_range_london_breakout.py verbatim
-- no re-specification after seeing results (Sec 89).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
import pandas as pd

from engine.corpus import load_range
from engine.features.significance import block_bootstrap_mean
from fx_h1_eurusd_asian_range_london_breakout import BLOCK_SIZE, FORWARD_HORIZONS_MIN, build_labeled, find_breakouts

HORIZON_FOR_YEARLY_CHECK = 60  # the horizon with the strongest, most consistent pooled effect


def main(start_year: int, end_year: int):
    full = load_range("EURUSD", f"{start_year}-01-01", f"{end_year}-12-31")
    print(f"Loaded {len(full):,} bars, {full.index.min()} .. {full.index.max()}")

    n_reversal, n_significant = 0, 0
    n_years_tested = 0
    for year in range(start_year, end_year + 1):
        block = full[(full.index >= pd.Timestamp(f"{year}-01-01", tz="UTC")) &
                     (full.index <= pd.Timestamp(f"{year}-12-31", tz="UTC"))]
        if len(block) < 1000:
            print(f"  {year}: too little data, skipping")
            continue
        labeled = build_labeled(block)
        marked = find_breakouts(labeled)
        events = marked[marked["break_dir"] != 0]
        if len(events) < 20:
            print(f"  {year}: too few events (n={len(events)}), skipping")
            continue

        log_close = np.log(block["close"])
        fwd = log_close.shift(-HORIZON_FOR_YEARLY_CHECK) - log_close
        sub_fwd = fwd.reindex(events.index).dropna()
        e = events.loc[sub_fwd.index]
        signed = sub_fwd * e["break_dir"]
        res = block_bootstrap_mean(signed.tolist(), block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
        sig = "SIGNIFICANT" if res.p_value < 0.05 else "not significant"
        lean = "reversal" if res.point_estimate < 0 else "continuation"
        if res.point_estimate < 0:
            n_reversal += 1
        if res.p_value < 0.05:
            n_significant += 1
        n_years_tested += 1
        print(f"  {year}: n={len(signed):,}, mean={res.point_estimate:+.6f}, p={res.p_value:.4f} [{sig}] ({lean})")

    print(f"\n{n_reversal}/{n_years_tested} years lean reversal; {n_significant}/{n_years_tested} individually significant.")
    print("Per Sec 72: a pooled/2-block result whose year-by-year record shows only 1-2 individually")
    print("significant years, or a dissenting year, should be treated with real caution, not dismissed")
    print("but not treated as durable either without further replication.")


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--start-year", type=int, default=2019)
    p.add_argument("--end-year", type=int, default=2025)
    args = p.parse_args()
    main(args.start_year, args.end_year)
