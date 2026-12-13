"""Phase B -- spread spike direction, EUR/USD and GBP/USD.

Implements `reports/PHASE_B_SPREAD_SPIKE_DIRECTION_PREREGISTRATION.md` in
full. Tests both continuation-signed AND fade-signed net-of-cost from the
start, per the established FX_H47/49 lesson on which direction is
economically relevant.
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
ZSCORE_WINDOW_DAYS = 20
HORIZONS_MIN = {"primary": 15, "secondary": 60}
BAR_MIN = 5
OUT_DIR = ROOT / "reports" / "phase_a_baseline"


def build_events(bars: pd.DataFrame) -> pd.DataFrame:
    bars_per_day = int(24 * 60 / BAR_MIN)
    window_bars = ZSCORE_WINDOW_DAYS * bars_per_day
    roll_mean = bars["spread"].shift(1).rolling(window_bars, min_periods=window_bars // 2).mean()
    roll_std = bars["spread"].shift(1).rolling(window_bars, min_periods=window_bars // 2).std()
    zscore = (bars["spread"] - roll_mean) / roll_std.replace(0, np.nan)

    events = pd.DataFrame(index=bars.index)
    events["direction"] = np.sign(bars["close"] - bars["open"])
    events["close"] = bars["close"]
    events["spread"] = bars["spread"]
    events["zscore"] = zscore
    thresh = zscore.dropna().quantile(0.90)
    events["is_event"] = zscore >= thresh
    return events[events["is_event"] & (events["direction"] != 0)].dropna(subset=["zscore"])


def forward_signed_return(bars: pd.DataFrame, events: pd.DataFrame, bars_ahead: int) -> pd.DataFrame:
    fut_close = bars["close"].shift(-bars_ahead)
    fut_spread_mean = bars["spread"].rolling(bars_ahead).mean().shift(-bars_ahead)
    out = events.copy()
    out["fwd_close"] = fut_close.reindex(out.index)
    out["fwd_spread"] = fut_spread_mean.reindex(out.index)
    out["cont_signed_return"] = out["direction"] * (out["fwd_close"] - out["close"])
    out["net_cont_signed_return"] = out["cont_signed_return"] - out["fwd_spread"]
    out["fade_signed_return"] = -out["cont_signed_return"]
    out["net_fade_signed_return"] = out["fade_signed_return"] - out["fwd_spread"]
    return out.dropna(subset=["fwd_close"])


def test_series(values: np.ndarray, n: int) -> tuple[float, float]:
    boot = block_bootstrap_mean(list(values), block_size=max(1, min(10, n // 20)), n_bootstrap=1000)
    return float(values.mean()), boot.p_value


def test_block(sub: pd.DataFrame, label: str) -> dict:
    n = len(sub)
    if n < 30:
        return {"label": label, "n": n, "note": "too few observations"}

    cont_bp = (sub["cont_signed_return"] * 10000).values
    net_cont_bp = (sub["net_cont_signed_return"] * 10000).values
    fade_bp = (sub["fade_signed_return"] * 10000).values
    net_fade_bp = (sub["net_fade_signed_return"] * 10000).values
    win = (sub["cont_signed_return"] > 0).astype(float)
    win_excess = (win - 0.5).values

    cont_mean, cont_p = test_series(cont_bp, n)
    net_cont_mean, net_cont_p = test_series(net_cont_bp, n)
    fade_mean, fade_p = test_series(fade_bp, n)
    net_fade_mean, net_fade_p = test_series(net_fade_bp, n)
    win_mean, win_p = test_series(win_excess, n)

    return {
        "label": label, "n": n,
        "win_rate": win_mean + 0.5, "win_rate_p": win_p,
        "cont_signed_return_bp": cont_mean, "cont_signed_return_p": cont_p,
        "net_cont_signed_return_bp": net_cont_mean, "net_cont_signed_return_p": net_cont_p,
        "fade_signed_return_bp": fade_mean, "fade_signed_return_p": fade_p,
        "net_fade_signed_return_bp": net_fade_mean, "net_fade_signed_return_p": net_fade_p,
    }


def main() -> None:
    all_rows = []
    for pair in PAIRS:
        print(f"\n=== {pair} ===")
        raw = load_range(pair, START, END)
        raw = drop_flat_bars(raw)
        bars = resample_5m(raw)
        events = build_events(bars)
        print(f"  {len(events)} spread-spike events")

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
                      f"cont={row.get('cont_signed_return_bp', float('nan')):.3f}bp (p={row.get('cont_signed_return_p', float('nan')):.3f}) "
                      f"net_cont={row.get('net_cont_signed_return_bp', float('nan')):.3f}bp (p={row.get('net_cont_signed_return_p', float('nan')):.3f}) "
                      f"net_fade={row.get('net_fade_signed_return_bp', float('nan')):.3f}bp (p={row.get('net_fade_signed_return_p', float('nan')):.3f})")

    results = pd.DataFrame(all_rows)
    results.to_csv(OUT_DIR / "phase_b_spread_spike_results.csv", index=False)
    print(f"\nSaved {len(results)} rows to {OUT_DIR / 'phase_b_spread_spike_results.csv'}")


if __name__ == "__main__":
    main()
