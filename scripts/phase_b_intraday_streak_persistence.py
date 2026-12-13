"""Phase B -- intraday 5-minute bar streak persistence, EUR/USD and GBP/USD.

Implements `reports/PHASE_B_INTRADAY_STREAK_PERSISTENCE_PREREGISTRATION.md`
in full. Fully causal by construction: fires at the streak's own
confirmation bar, using only that bar and priors -- no forward-looking
confirmation, avoiding the retrospective-confirmation trap already
documented as a critical bug class in a sibling project.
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

PAIRS = ["EURUSD", "GBPUSD"]
START, END = "2015-01-01", "2025-12-31"
DEV_END = "2020-12-31"
VAL_START = "2021-01-01"
STREAK_LEN = 3
HORIZONS_MIN = {"primary": 15, "secondary": 60}
BAR_MIN = 5
OUT_DIR = ROOT / "reports" / "phase_a_baseline"


def build_streak_events(bars: pd.DataFrame) -> pd.DataFrame:
    direction = np.sign(bars["close"].diff())
    # A streak of length STREAK_LEN ending at bar t: the last STREAK_LEN direction values are
    # identical and nonzero. Fires the FIRST time this becomes true (i.e. direction[t] differs
    # from being part of an already-longer-flagged streak) -- achieved by also requiring the bar
    # STREAK_LEN+1 back to NOT match (so we don't re-fire on every bar of an extending streak).
    same_as_prev = direction == direction.shift(1)
    run_len = same_as_prev.astype(int).groupby((~same_as_prev).cumsum()).cumsum() + 1
    run_len = run_len.where(direction != 0, 0)
    is_confirmation = (run_len == STREAK_LEN)

    events = pd.DataFrame(index=bars.index)
    events["direction"] = direction
    events["close"] = bars["close"]
    events["spread"] = bars["spread"]
    events["is_event"] = is_confirmation
    return events[events["is_event"]].dropna(subset=["direction"])


def forward_signed_return(bars: pd.DataFrame, events: pd.DataFrame, bars_ahead: int) -> pd.DataFrame:
    fut_close = bars["close"].shift(-bars_ahead)
    fut_spread_mean = bars["spread"].rolling(bars_ahead).mean().shift(-bars_ahead)
    out = events.copy()
    out["fwd_close"] = fut_close.reindex(out.index)
    out["fwd_spread"] = fut_spread_mean.reindex(out.index)
    out["signed_return"] = out["direction"] * (out["fwd_close"] - out["close"])
    out["net_signed_return"] = out["signed_return"] - out["fwd_spread"]
    return out.dropna(subset=["fwd_close"])


def test_block(sub: pd.DataFrame, label: str) -> dict:
    n = len(sub)
    if n < 30:
        return {"label": label, "n": n, "note": "too few observations"}
    ret_bp = (sub["signed_return"] * 10000).values
    net_bp = (sub["net_signed_return"] * 10000).values
    # Fade-direction (bet AGAINST the streak) gross and net -- the economically relevant direction
    # once the sign of the gross finding (reversal, not continuation) is known.
    fade_gross_bp = -ret_bp
    spread_bp = ret_bp - net_bp
    fade_net_bp = fade_gross_bp - spread_bp
    win = (sub["signed_return"] > 0).astype(float)
    win_excess = (win - 0.5).values

    ret_boot = block_bootstrap_mean(list(ret_bp), block_size=max(1, min(10, n // 20)), n_bootstrap=1000)
    net_boot = block_bootstrap_mean(list(net_bp), block_size=max(1, min(10, n // 20)), n_bootstrap=1000)
    win_boot = block_bootstrap_mean(list(win_excess), block_size=max(1, min(10, n // 20)), n_bootstrap=1000)
    fade_net_boot = block_bootstrap_mean(list(fade_net_bp), block_size=max(1, min(10, n // 20)), n_bootstrap=1000)

    return {
        "label": label, "n": n,
        "win_rate": float(win.mean()), "win_rate_p": win_boot.p_value,
        "mean_signed_return_bp": float(ret_bp.mean()), "mean_signed_return_p": ret_boot.p_value,
        "net_mean_signed_return_bp": float(net_bp.mean()), "net_mean_signed_return_p": net_boot.p_value,
        "fade_net_mean_return_bp": float(fade_net_bp.mean()), "fade_net_mean_return_p": fade_net_boot.p_value,
    }


def main() -> None:
    all_rows = []
    for pair in PAIRS:
        print(f"\n=== {pair} ===")
        raw = load_range(pair, START, END)
        raw = drop_flat_bars(raw)
        bars = resample_5m(raw)
        events = build_streak_events(bars)
        print(f"  {len(events)} streak-confirmation events (streak length {STREAK_LEN})")

        for horizon_role, h_min in HORIZONS_MIN.items():
            bars_ahead = h_min // BAR_MIN
            fx = forward_signed_return(bars, events, bars_ahead)
            dev = fx[fx.index <= pd.Timestamp(DEV_END, tz="UTC")]
            val = fx[fx.index >= pd.Timestamp(VAL_START, tz="UTC")]
            for block_name, block_df in [("development", dev), ("validation", val)]:
                row = test_block(block_df, f"{block_name}_{horizon_role}")
                row.update({"pair": pair, "horizon_min": h_min, "horizon_role": horizon_role, "block": block_name})
                all_rows.append(row)
                print(f"  [{horizon_role}={h_min}m, {block_name}] n={row.get('n')} "
                      f"win_rate={row.get('win_rate', float('nan')):.4f} (p={row.get('win_rate_p', float('nan')):.3f}) "
                      f"signed_ret={row.get('mean_signed_return_bp', float('nan')):.3f}bp "
                      f"(p={row.get('mean_signed_return_p', float('nan')):.3f}) "
                      f"net={row.get('net_mean_signed_return_bp', float('nan')):.3f}bp "
                      f"(p={row.get('net_mean_signed_return_p', float('nan')):.3f})")

    results = pd.DataFrame(all_rows)
    results.to_csv(OUT_DIR / "phase_b_intraday_streak_results.csv", index=False)
    print(f"\nSaved {len(results)} rows to {OUT_DIR / 'phase_b_intraday_streak_results.csv'}")


if __name__ == "__main__":
    main()
