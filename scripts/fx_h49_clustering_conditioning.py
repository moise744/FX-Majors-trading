"""FX_H49 x FX_H52 -- clustering-ratio conditioning of the streak-reversal
candidate.

Implements `reports/FX_H49_CLUSTERING_CONDITIONING_PREREGISTRATION.md` in
full. Reuses FX_H49's own frozen event population/fade-return and
FX_H52's own frozen clustering-ratio computation verbatim, unchanged.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine.corpus import load_range, drop_flat_bars  # noqa: E402
from engine.features.significance import block_bootstrap_mean  # noqa: E402
from phase_a_baseline_eurusd_gbpusd import resample_5m  # noqa: E402
from phase_b_intraday_streak_persistence import build_streak_events  # noqa: E402
from phase_b_volume_clustering_volatility import build_clustering_ratio  # noqa: E402

PAIRS = ["EURUSD", "GBPUSD"]
START, END = "2015-01-01", "2025-12-31"
DEV_END = "2020-12-31"
VAL_START = "2021-01-01"
HORIZONS_MIN = {"primary": 15, "secondary": 60}
BAR_MIN = 5
OUT_DIR = ROOT / "reports" / "phase_a_baseline"


def forward_fade_return(bars: pd.DataFrame, events: pd.DataFrame, bars_ahead: int) -> pd.DataFrame:
    fut_close = bars["close"].shift(-bars_ahead)
    fut_spread_mean = bars["spread"].rolling(bars_ahead).mean().shift(-bars_ahead)
    out = events.copy()
    out["fwd_close"] = fut_close.reindex(out.index)
    out["fwd_spread"] = fut_spread_mean.reindex(out.index)
    out["fade_gross_return"] = -out["direction"] * (out["fwd_close"] - out["close"])
    out["fade_net_return"] = out["fade_gross_return"] - out["fwd_spread"]
    return out.dropna(subset=["fwd_close"])


def test_tercile(sub: pd.DataFrame, label: str) -> dict:
    n = len(sub)
    if n < 30:
        return {"label": label, "n": n, "note": "too few observations"}
    gross_bp = (sub["fade_gross_return"] * 10000).values
    net_bp = (sub["fade_net_return"] * 10000).values
    win = (sub["fade_gross_return"] > 0).astype(float)

    gross_boot = block_bootstrap_mean(list(gross_bp), block_size=max(1, min(10, n // 20)), n_bootstrap=1000)
    net_boot = block_bootstrap_mean(list(net_bp), block_size=max(1, min(10, n // 20)), n_bootstrap=1000)
    return {
        "label": label, "n": n, "win_rate": float(win.mean()),
        "mean_gross_bp": gross_boot.point_estimate, "gross_p": gross_boot.p_value,
        "mean_net_bp": net_boot.point_estimate, "net_p": net_boot.p_value,
    }


def main() -> None:
    all_rows = []
    for pair in PAIRS:
        print(f"\n=== {pair} ===")
        raw = load_range(pair, START, END)
        raw = drop_flat_bars(raw)
        bars = resample_5m(raw)
        events = build_streak_events(bars)
        clustering = build_clustering_ratio(bars)

        for horizon_role, h_min in HORIZONS_MIN.items():
            bars_ahead = h_min // BAR_MIN
            fx = forward_fade_return(bars, events, bars_ahead)
            fx["clustering_ratio"] = clustering.reindex(fx.index)
            fx = fx.dropna(subset=["clustering_ratio"])

            dev = fx[fx.index <= pd.Timestamp(DEV_END, tz="UTC")]
            val = fx[fx.index >= pd.Timestamp(VAL_START, tz="UTC")]
            for block_name, block_df in [("development", dev), ("validation", val)]:
                terc = pd.qcut(block_df["clustering_ratio"], 3, labels=["low", "mid", "high"], duplicates="drop")
                for terc_name in ["low", "mid", "high"]:
                    sub = block_df[terc == terc_name]
                    row = test_tercile(sub, f"{block_name}_{horizon_role}_{terc_name}")
                    row.update({"pair": pair, "horizon_min": h_min, "horizon_role": horizon_role,
                                 "block": block_name, "tercile": terc_name})
                    all_rows.append(row)
                    print(f"  [{horizon_role}={h_min}m, {block_name}, {terc_name}] n={row.get('n')} "
                          f"win_rate={row.get('win_rate', float('nan')):.4f} "
                          f"gross={row.get('mean_gross_bp', float('nan')):.3f}bp (p={row.get('gross_p', float('nan')):.3f}) "
                          f"net={row.get('mean_net_bp', float('nan')):.3f}bp (p={row.get('net_p', float('nan')):.3f})")

    results = pd.DataFrame(all_rows)
    results.to_csv(OUT_DIR / "fx_h49_clustering_conditioning_results.csv", index=False)
    print(f"\nSaved {len(results)} rows to {OUT_DIR / 'fx_h49_clustering_conditioning_results.csv'}")


if __name__ == "__main__":
    main()
