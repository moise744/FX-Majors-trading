"""Phase B -- real spread level -> forward realized volatility, EUR/USD
and GBP/USD. Question A (magnitude) only.

Implements `reports/PHASE_B_SPREAD_LEVEL_VOLATILITY_PREREGISTRATION.md`
in full. Reuses FX_H52's own verified forward-realized-vol computation
verbatim.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine.corpus import load_range, drop_flat_bars  # noqa: E402
from engine.features.significance import block_bootstrap_difference  # noqa: E402
from phase_a_baseline_eurusd_gbpusd import resample_5m  # noqa: E402
from phase_b_volume_clustering_volatility import build_forward_realized_vol  # noqa: E402

PAIRS = ["EURUSD", "GBPUSD"]
START, END = "2015-01-01", "2025-12-31"
DEV_END = "2020-12-31"
VAL_START = "2021-01-01"
HORIZONS_MIN = {"primary": 60, "secondary": 15}
BAR_MIN = 5
OUT_DIR = ROOT / "reports" / "phase_a_baseline"


def test_terciles(dev_or_val: pd.DataFrame, label: str) -> dict:
    d = dev_or_val.dropna(subset=["spread_level", "fwd_vol"])
    n = len(d)
    if n < 90:
        return {"label": label, "n": n, "note": "too few observations"}
    terc = pd.qcut(d["spread_level"], 3, labels=["low", "mid", "high"], duplicates="drop")
    low_vals = d.loc[terc == "low", "fwd_vol"].dropna().values
    high_vals = d.loc[terc == "high", "fwd_vol"].dropna().values
    if len(low_vals) < 30 or len(high_vals) < 30:
        return {"label": label, "n": n, "note": "too few per-tercile observations"}

    diff = block_bootstrap_difference(list(high_vals), list(low_vals),
                                       block_size_a=max(1, min(10, len(high_vals) // 20)),
                                       block_size_b=max(1, min(10, len(low_vals) // 20)),
                                       n_bootstrap=1000)
    return {
        "label": label, "n": n,
        "n_low": len(low_vals), "n_high": len(high_vals),
        "mean_fwd_vol_low": float(np.mean(low_vals)), "mean_fwd_vol_high": float(np.mean(high_vals)),
        "diff_high_minus_low": diff.point_estimate, "diff_p": diff.p_value,
    }


def main() -> None:
    all_rows = []
    for pair in PAIRS:
        print(f"\n=== {pair} ===")
        raw1m = load_range(pair, START, END)
        raw1m = drop_flat_bars(raw1m)
        bars5m = resample_5m(raw1m)
        spread_level = bars5m["spread"]
        print(f"  {len(bars5m)} 5-minute bars")

        for horizon_role, h_min in HORIZONS_MIN.items():
            fwd_vol = build_forward_realized_vol(raw1m, bars5m.index, h_min)
            combined = pd.DataFrame({"spread_level": spread_level, "fwd_vol": fwd_vol})
            dev = combined[combined.index <= pd.Timestamp(DEV_END, tz="UTC")]
            val = combined[combined.index >= pd.Timestamp(VAL_START, tz="UTC")]
            for block_name, block_df in [("development", dev), ("validation", val)]:
                row = test_terciles(block_df, f"{block_name}_{horizon_role}")
                row.update({"pair": pair, "horizon_min": h_min, "horizon_role": horizon_role, "block": block_name})
                all_rows.append(row)
                print(f"  [{horizon_role}={h_min}m, {block_name}] n={row.get('n')} "
                      f"low_vol={row.get('mean_fwd_vol_low', float('nan')):.6f} "
                      f"high_vol={row.get('mean_fwd_vol_high', float('nan')):.6f} "
                      f"diff={row.get('diff_high_minus_low', float('nan')):.6f} "
                      f"(p={row.get('diff_p', float('nan')):.3f})")

    results = pd.DataFrame(all_rows)
    results.to_csv(OUT_DIR / "phase_b_spread_level_volatility_results.csv", index=False)
    print(f"\nSaved {len(results)} rows to {OUT_DIR / 'phase_b_spread_level_volatility_results.csv'}")


if __name__ == "__main__":
    main()
