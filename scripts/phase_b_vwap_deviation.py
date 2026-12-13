"""Phase B -- intraday VWAP deviation, EUR/USD and GBP/USD.

Implements `reports/PHASE_B_VWAP_DEVIATION_PREREGISTRATION.md` in full.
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


def build_vwap_deviation(bars: pd.DataFrame) -> pd.Series:
    typical = (bars["high"] + bars["low"] + bars["close"]) / 3
    date_key = bars.index.date
    cum_pv = (typical * bars["volume"]).groupby(date_key).cumsum()
    cum_v = bars["volume"].groupby(date_key).cumsum()
    vwap = cum_pv / cum_v.replace(0, np.nan)
    deviation = bars["close"] - vwap
    return deviation


def build_events(bars: pd.DataFrame) -> pd.DataFrame:
    deviation = build_vwap_deviation(bars)
    bars_per_day = int(24 * 60 / BAR_MIN)
    window_bars = ZSCORE_WINDOW_DAYS * bars_per_day
    roll_mean = deviation.shift(1).rolling(window_bars, min_periods=window_bars // 2).mean()
    roll_std = deviation.shift(1).rolling(window_bars, min_periods=window_bars // 2).std()
    zscore = (deviation - roll_mean) / roll_std.replace(0, np.nan)

    events = pd.DataFrame(index=bars.index)
    events["deviation"] = deviation
    events["zscore"] = zscore
    events["close"] = bars["close"]
    events["spread"] = bars["spread"]
    events["is_event"] = zscore.abs() >= zscore.dropna().quantile(0.90) if len(zscore.dropna()) > 0 else False
    # Use a fixed decile threshold on absolute z-score computed over the whole causal-eligible
    # series once (not re-derived per bar), consistent with "extreme decile" as pre-registered.
    thresh = zscore.dropna().abs().quantile(0.90)
    events["is_event"] = zscore.abs() >= thresh
    return events[events["is_event"]].dropna(subset=["zscore"])


def forward_signed_return(bars: pd.DataFrame, events: pd.DataFrame, bars_ahead: int) -> pd.DataFrame:
    fut_close = bars["close"].shift(-bars_ahead)
    fut_spread_mean = bars["spread"].rolling(bars_ahead).mean().shift(-bars_ahead)
    out = events.copy()
    out["fwd_close"] = fut_close.reindex(out.index)
    out["fwd_spread"] = fut_spread_mean.reindex(out.index)
    raw_fwd_ret = out["fwd_close"] - out["close"]
    out["reversion_signed_return"] = -np.sign(out["deviation"]) * raw_fwd_ret
    out["net_reversion_signed_return"] = out["reversion_signed_return"] - out["fwd_spread"]
    return out.dropna(subset=["fwd_close"])


def test_block(sub: pd.DataFrame, label: str) -> dict:
    n = len(sub)
    if n < 30:
        return {"label": label, "n": n, "note": "too few observations"}
    ret_bp = (sub["reversion_signed_return"] * 10000).values
    net_bp = (sub["net_reversion_signed_return"] * 10000).values
    win = (sub["reversion_signed_return"] > 0).astype(float)
    win_excess = (win - 0.5).values

    ret_boot = block_bootstrap_mean(list(ret_bp), block_size=max(1, min(10, n // 20)), n_bootstrap=1000)
    net_boot = block_bootstrap_mean(list(net_bp), block_size=max(1, min(10, n // 20)), n_bootstrap=1000)
    win_boot = block_bootstrap_mean(list(win_excess), block_size=max(1, min(10, n // 20)), n_bootstrap=1000)

    return {
        "label": label, "n": n,
        "win_rate": float(win.mean()), "win_rate_p": win_boot.p_value,
        "mean_reversion_return_bp": float(ret_bp.mean()), "mean_reversion_return_p": ret_boot.p_value,
        "net_mean_reversion_return_bp": float(net_bp.mean()), "net_mean_reversion_return_p": net_boot.p_value,
    }


def main() -> None:
    all_rows = []
    for pair in PAIRS:
        print(f"\n=== {pair} ===")
        raw = load_range(pair, START, END)
        raw = drop_flat_bars(raw)
        bars = resample_5m(raw)
        events = build_events(bars)
        print(f"  {len(events)} extreme-VWAP-deviation events")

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
                      f"rev_ret={row.get('mean_reversion_return_bp', float('nan')):.3f}bp "
                      f"(p={row.get('mean_reversion_return_p', float('nan')):.3f}) "
                      f"net={row.get('net_mean_reversion_return_bp', float('nan')):.3f}bp "
                      f"(p={row.get('net_mean_reversion_return_p', float('nan')):.3f})")

    results = pd.DataFrame(all_rows)
    results.to_csv(OUT_DIR / "phase_b_vwap_deviation_results.csv", index=False)
    print(f"\nSaved {len(results)} rows to {OUT_DIR / 'phase_b_vwap_deviation_results.csv'}")


if __name__ == "__main__":
    main()
