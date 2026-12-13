"""FX_H2 year-by-year replication check (LOW-volume tercile only, the
one subset showing any real signal in the preliminary 2019/2020 look),
per RESEARCH_RULES.md Sec 72's own "one-year concentration" caution and Sec 68's
own replication-across-time requirement. Reuses the identical frozen
construction from fx_h2_extreme_move_volume_confirmation.py verbatim.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
import pandas as pd

from engine.corpus import load_range
from engine.features.significance import block_bootstrap_mean
from fx_h2_extreme_move_volume_confirmation import (
    BAR_MINUTES, BLOCK_SIZE, EXTREME_DECILE, build_signal,
)

HORIZON_FOR_YEARLY_CHECK = 60


def main(start_year: int, end_year: int):
    full = load_range("EURUSD", f"{start_year}-01-01", f"{end_year}-12-31")
    bars = build_signal(full)
    print(f"Loaded {len(full):,} 1-minute bars -> {len(bars):,} {BAR_MINUTES}-minute bars")

    n_reversal, n_significant, n_years_tested = 0, 0, 0
    for year in range(start_year, end_year + 1):
        block = bars[(bars.index >= pd.Timestamp(f"{year}-01-01", tz="UTC")) &
                     (bars.index <= pd.Timestamp(f"{year}-12-31", tz="UTC"))]
        valid = block.dropna(subset=["ret_z", "volume_z"])
        if len(valid) < 500:
            print(f"  {year}: too little data, skipping")
            continue
        threshold = valid["ret_z"].abs().quantile(EXTREME_DECILE)
        events = valid[(valid["ret_z"].abs() >= threshold) & (valid["direction"] != 0)]
        vol_lo = events["volume_z"].quantile(1 / 3)
        low_vol = events[events["volume_z"] <= vol_lo]
        if len(low_vol) < 20:
            print(f"  {year}: too few LOW-volume events (n={len(low_vol)}), skipping")
            continue

        log_close = np.log(block["close"])
        h_bars = max(1, HORIZON_FOR_YEARLY_CHECK // BAR_MINUTES)
        fwd = log_close.shift(-h_bars) - log_close
        sub_fwd = fwd.reindex(low_vol.index).dropna()
        e = low_vol.loc[sub_fwd.index]
        signed = sub_fwd * e["direction"]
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


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--start-year", type=int, default=2019)
    p.add_argument("--end-year", type=int, default=2025)
    args = p.parse_args()
    main(args.start_year, args.end_year)
