"""Phase B -- lagged spread spike direction (delayed entry), EUR/USD and
GBP/USD.

Implements `reports/PHASE_B_LAGGED_SPREAD_SPIKE_PREREGISTRATION.md` in
full. Reuses FX_H50's own event detection verbatim; the only change is
entry delayed one bar past the spike, using the FOLLOWING bar's own real
spread as cost.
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
from phase_b_spread_spike_direction import build_events  # noqa: E402

PAIRS = ["EURUSD", "GBPUSD"]
START, END = "2015-01-01", "2025-12-31"
DEV_END = "2020-12-31"
VAL_START = "2021-01-01"
HORIZONS_MIN = {"primary": 15, "secondary": 60}
BAR_MIN = 5
OUT_DIR = ROOT / "reports" / "phase_a_baseline"


def forward_delayed_fade_return(bars: pd.DataFrame, events: pd.DataFrame, bars_ahead: int) -> pd.DataFrame:
    """Entry at the bar immediately following the spike (index+1), using
    that bar's own close and spread. Forward measured `bars_ahead` bars
    past THAT entry point, fade-signed against the spike bar's own
    original direction."""
    entry_close = bars["close"].shift(-1)
    entry_spread = bars["spread"].shift(-1)
    fut_close = bars["close"].shift(-1 - bars_ahead)
    fut_spread_mean = bars["spread"].shift(-1).rolling(bars_ahead).mean().shift(-bars_ahead)

    out = events.copy()
    out["entry_close"] = entry_close.reindex(out.index)
    out["entry_spread"] = entry_spread.reindex(out.index)
    out["fwd_close"] = fut_close.reindex(out.index)
    out["fwd_spread"] = fut_spread_mean.reindex(out.index)
    # Fade the spike bar's own original direction, from the delayed entry point.
    out["fade_signed_return"] = -out["direction"] * (out["fwd_close"] - out["entry_close"])
    # Single round-turn spread crossing (matching FX_H45-50's own established convention) --
    # NOT entry_spread + fwd_spread, which would double-count the cost. fwd_spread already
    # represents the mean spread over the window from the (delayed) entry point forward.
    out["net_fade_signed_return"] = out["fade_signed_return"] - out["fwd_spread"]
    return out.dropna(subset=["fwd_close", "entry_close"])


def test_block(sub: pd.DataFrame, label: str) -> dict:
    n = len(sub)
    if n < 30:
        return {"label": label, "n": n, "note": "too few observations"}
    fade_bp = (sub["fade_signed_return"] * 10000).values
    net_bp = (sub["net_fade_signed_return"] * 10000).values
    win = (sub["fade_signed_return"] > 0).astype(float)
    win_excess = (win - 0.5).values

    fade_boot = block_bootstrap_mean(list(fade_bp), block_size=max(1, min(10, n // 20)), n_bootstrap=1000)
    net_boot = block_bootstrap_mean(list(net_bp), block_size=max(1, min(10, n // 20)), n_bootstrap=1000)
    win_boot = block_bootstrap_mean(list(win_excess), block_size=max(1, min(10, n // 20)), n_bootstrap=1000)

    return {
        "label": label, "n": n,
        "win_rate": float(win.mean()), "win_rate_p": win_boot.p_value,
        "fade_signed_return_bp": float(fade_bp.mean()), "fade_signed_return_p": fade_boot.p_value,
        "net_fade_signed_return_bp": float(net_bp.mean()), "net_fade_signed_return_p": net_boot.p_value,
    }


def main() -> None:
    all_rows = []
    for pair in PAIRS:
        print(f"\n=== {pair} ===")
        raw = load_range(pair, START, END)
        raw = drop_flat_bars(raw)
        bars = resample_5m(raw)
        events = build_events(bars)
        print(f"  {len(events)} spread-spike events (same detection as FX_H50)")

        for horizon_role, h_min in HORIZONS_MIN.items():
            bars_ahead = h_min // BAR_MIN
            fx = forward_delayed_fade_return(bars, events, bars_ahead)
            dev = fx[fx.index <= pd.Timestamp(DEV_END, tz="UTC")]
            val = fx[fx.index >= pd.Timestamp(VAL_START, tz="UTC")]
            for block_name, block_df in [("development", dev), ("validation", val)]:
                row = test_block(block_df, f"{block_name}_{horizon_role}")
                row.update({"pair": pair, "horizon_min": h_min, "horizon_role": horizon_role, "block": block_name})
                all_rows.append(row)
                print(f"  [{horizon_role}={h_min}m, {block_name}] n={row.get('n')} "
                      f"win_rate={row.get('win_rate', float('nan')):.4f} (p={row.get('win_rate_p', float('nan')):.3f}) "
                      f"fade_ret={row.get('fade_signed_return_bp', float('nan')):.3f}bp "
                      f"(p={row.get('fade_signed_return_p', float('nan')):.3f}) "
                      f"net={row.get('net_fade_signed_return_bp', float('nan')):.3f}bp "
                      f"(p={row.get('net_fade_signed_return_p', float('nan')):.3f})")

    results = pd.DataFrame(all_rows)
    results.to_csv(OUT_DIR / "phase_b_lagged_spread_spike_results.csv", index=False)
    print(f"\nSaved {len(results)} rows to {OUT_DIR / 'phase_b_lagged_spread_spike_results.csv'}")


if __name__ == "__main__":
    main()
