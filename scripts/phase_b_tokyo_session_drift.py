"""Phase B -- Tokyo/Asian session drift, EUR/USD and GBP/USD.

Implements `reports/PHASE_B_TOKYO_SESSION_DRIFT_PREREGISTRATION.md` in full.
Reuses Phase A's own resample/forward-excursion/session-label logic
verbatim (`scripts/phase_a_baseline_eurusd_gbpusd.py`), frozen exactly as
computed there -- only the split and the significance/cost tests are new.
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
from phase_a_baseline_eurusd_gbpusd import resample_5m, forward_excursions  # noqa: E402

PAIRS = ["EURUSD", "GBPUSD"]
START, END = "2015-01-01", "2025-12-31"
DEV_END = "2020-12-31"
VAL_START = "2021-01-01"
HORIZONS_MIN = {"primary": 60, "secondary": 15}
BAR_MIN = 5
SPREAD_ROUND_TURN_MULT = 1  # one spread crossing per round-turn trade, the corpus's own real spread
OUT_DIR = ROOT / "reports" / "phase_a_baseline"


def test_block(fx_tokyo: pd.DataFrame, label: str) -> dict:
    n = len(fx_tokyo)
    if n < 30:
        return {"label": label, "n": n, "note": "too few observations"}
    win = (fx_tokyo["fwd_return"] > 0).astype(float)
    win_excess = (win - 0.5).values
    ret_bp = (fx_tokyo["fwd_return"] * 10000).values
    net_ret_bp = ((fx_tokyo["fwd_return"] - fx_tokyo["spread"] * SPREAD_ROUND_TURN_MULT) * 10000).values

    win_boot = block_bootstrap_mean(list(win_excess), block_size=max(1, min(20, n // 20)), n_bootstrap=1000)
    ret_boot = block_bootstrap_mean(list(ret_bp), block_size=max(1, min(20, n // 20)), n_bootstrap=1000)
    net_boot = block_bootstrap_mean(list(net_ret_bp), block_size=max(1, min(20, n // 20)), n_bootstrap=1000)

    mfe = fx_tokyo["mfe_long"].mean()
    mae = fx_tokyo["mae_long"].mean()

    return {
        "label": label, "n": n,
        "win_rate": float(win.mean()), "win_rate_p": win_boot.p_value,
        "mean_return_bp": float(ret_bp.mean()), "mean_return_p": ret_boot.p_value,
        "net_mean_return_bp": float(net_ret_bp.mean()), "net_mean_return_p": net_boot.p_value,
        "mfe_mae_ratio": float(mfe / mae) if mae > 0 else float("nan"),
        "mean_spread_bp": float((fx_tokyo["spread"] * 10000).mean()),
    }


def main() -> None:
    all_rows = []
    for pair in PAIRS:
        print(f"\n=== {pair} ===")
        raw = load_range(pair, START, END)
        raw = drop_flat_bars(raw)
        bars = resample_5m(raw)

        dev_bars = bars[bars.index <= pd.Timestamp(DEV_END, tz="UTC")]
        val_bars = bars[bars.index >= pd.Timestamp(VAL_START, tz="UTC")]
        print(f"  dev: {len(dev_bars)} bars ({dev_bars.index.min()}..{dev_bars.index.max()})")
        print(f"  val: {len(val_bars)} bars ({val_bars.index.min()}..{val_bars.index.max()})")

        for horizon_role, h_min in HORIZONS_MIN.items():
            bars_ahead = h_min // BAR_MIN
            for block_name, block_bars in [("development", dev_bars), ("validation", val_bars)]:
                fx = forward_excursions(block_bars, bars_ahead)
                tokyo_fx = fx[fx["session"] == "tokyo"]
                row = test_block(tokyo_fx, f"{block_name}_{horizon_role}")
                row.update({"pair": pair, "horizon_min": h_min, "horizon_role": horizon_role, "block": block_name})
                all_rows.append(row)
                print(f"  [{horizon_role}={h_min}m, {block_name}] n={row.get('n')} "
                      f"win_rate={row.get('win_rate', float('nan')):.4f} (p={row.get('win_rate_p', float('nan')):.3f}) "
                      f"mean_ret={row.get('mean_return_bp', float('nan')):.3f}bp (p={row.get('mean_return_p', float('nan')):.3f}) "
                      f"net_ret={row.get('net_mean_return_bp', float('nan')):.3f}bp (p={row.get('net_mean_return_p', float('nan')):.3f}) "
                      f"mfe/mae={row.get('mfe_mae_ratio', float('nan')):.3f}")

    results = pd.DataFrame(all_rows)
    results.to_csv(OUT_DIR / "phase_b_tokyo_session_drift_results.csv", index=False)
    print(f"\nSaved {len(results)} rows to {OUT_DIR / 'phase_b_tokyo_session_drift_results.csv'}")


if __name__ == "__main__":
    main()
