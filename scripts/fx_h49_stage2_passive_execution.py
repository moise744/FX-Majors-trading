"""FX_H49 Stage 2 -- passive (limit-order) execution cost sensitivity.

Implements `reports/FX_H49_STAGE2_PASSIVE_EXECUTION_PREREGISTRATION.md`
in full. Reuses FX_H49's own frozen event population and fade-direction
gross return verbatim -- only the cost term changes across three
disclosed scenarios (full/half/zero).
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

PAIRS = ["EURUSD", "GBPUSD"]
START, END = "2015-01-01", "2025-12-31"
DEV_END = "2020-12-31"
VAL_START = "2021-01-01"
HORIZONS_MIN = {"primary": 15, "secondary": 60}
BAR_MIN = 5
COST_SCENARIOS = {"full": 1.0, "half": 0.5, "zero": 0.0}
OUT_DIR = ROOT / "reports" / "phase_a_baseline"


def forward_fade_return(bars: pd.DataFrame, events: pd.DataFrame, bars_ahead: int) -> pd.DataFrame:
    fut_close = bars["close"].shift(-bars_ahead)
    fut_spread_mean = bars["spread"].rolling(bars_ahead).mean().shift(-bars_ahead)
    out = events.copy()
    out["fwd_close"] = fut_close.reindex(out.index)
    out["fwd_spread"] = fut_spread_mean.reindex(out.index)
    # Fade the streak's own direction (the economically relevant trade, per FX_H49's own confirmed
    # reversal finding) -- gross return, cost applied separately per scenario below.
    out["fade_gross_return"] = -out["direction"] * (out["fwd_close"] - out["close"])
    return out.dropna(subset=["fwd_close"])


def test_scenario(sub: pd.DataFrame, cost_mult: float, label: str) -> dict:
    n = len(sub)
    if n < 30:
        return {"label": label, "n": n, "note": "too few observations"}
    gross_bp = (sub["fade_gross_return"] * 10000).values
    cost_bp = (sub["fwd_spread"] * 10000).values * cost_mult
    net_bp = gross_bp - cost_bp

    net_boot = block_bootstrap_mean(list(net_bp), block_size=max(1, min(10, n // 20)), n_bootstrap=1000)
    return {
        "label": label, "n": n,
        "mean_gross_bp": float(gross_bp.mean()),
        "mean_cost_bp": float(cost_bp.mean()),
        "mean_net_bp": float(net_bp.mean()), "net_p": net_boot.p_value,
    }


def main() -> None:
    all_rows = []
    for pair in PAIRS:
        print(f"\n=== {pair} ===")
        raw = load_range(pair, START, END)
        raw = drop_flat_bars(raw)
        bars = resample_5m(raw)
        events = build_streak_events(bars)

        for horizon_role, h_min in HORIZONS_MIN.items():
            bars_ahead = h_min // BAR_MIN
            fx = forward_fade_return(bars, events, bars_ahead)
            dev = fx[fx.index <= pd.Timestamp(DEV_END, tz="UTC")]
            val = fx[fx.index >= pd.Timestamp(VAL_START, tz="UTC")]
            for block_name, block_df in [("development", dev), ("validation", val)]:
                for scenario_name, cost_mult in COST_SCENARIOS.items():
                    row = test_scenario(block_df, cost_mult, f"{block_name}_{horizon_role}_{scenario_name}")
                    row.update({"pair": pair, "horizon_min": h_min, "horizon_role": horizon_role,
                                 "block": block_name, "scenario": scenario_name})
                    all_rows.append(row)
                    print(f"  [{horizon_role}={h_min}m, {block_name}, {scenario_name}-cost] n={row.get('n')} "
                          f"gross={row.get('mean_gross_bp', float('nan')):.3f}bp "
                          f"cost={row.get('mean_cost_bp', float('nan')):.3f}bp "
                          f"net={row.get('mean_net_bp', float('nan')):.3f}bp (p={row.get('net_p', float('nan')):.3f})")

    results = pd.DataFrame(all_rows)
    results.to_csv(OUT_DIR / "fx_h49_stage2_passive_execution_results.csv", index=False)
    print(f"\nSaved {len(results)} rows to {OUT_DIR / 'fx_h49_stage2_passive_execution_results.csv'}")


if __name__ == "__main__":
    main()
