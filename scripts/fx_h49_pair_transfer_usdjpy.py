"""FX_H49 pair-transfer check on USD/JPY, per RESEARCH_RULES.md Sec 93. FX_H49's
own finding (a decisive, cleanest-in-program two-gate REVERSAL after a
3-bar same-direction 5-minute streak, cost-rejected on EUR/USD and
GBP/USD by an ordinary magnitude/power limitation, not an endogenous
one) is a general market-microstructure claim (short-term overextension
->pullback), not an EUR/USD-or-GBP/USD-specific one -- tested here on
USD/JPY, per the owner's own explicit redirect (2026-09-20, RESEARCH_RULES.md
Sec 0.7.5): does a similarly-sized real edge clear cost on a pair with a
different spread-to-volatility ratio?

**A genuine methodological correction made before running this, disclosed
explicitly**: FX_H45-53's own established "bp" convention computed
`raw_price_diff * 10000` -- NOT divided by the price level -- which
closely approximates true percentage-based basis points for EUR/USD and
GBP/USD (both priced near 1.0-1.5) but would badly overstate true bp for
USD/JPY (priced near ~110-160), by roughly 100x, since a JPY-pair pip is
0.01 not 0.0001. This did not affect any EUR/USD/GBP/USD cost-rejection
CONCLUSION (edge and cost used the identical scaling within each test,
so the ratio between them was always correct even though the absolute
"bp" label was an approximation) -- but a genuine cross-pair magnitude
comparison, which is the entire point of this pair-transfer test,
requires TRUE percentage-based basis points: `(price_diff / price_level)
* 10000`. This script uses the corrected convention throughout.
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

PAIR = "USDJPY"
START, END = "2015-01-01", "2025-12-31"
DEV_END = "2020-12-31"
VAL_START = "2021-01-01"
HORIZONS_MIN = {"primary": 15, "secondary": 60}
BAR_MIN = 5
OUT_DIR = ROOT / "reports" / "phase_a_baseline"


def forward_signed_return_true_bp(bars: pd.DataFrame, events: pd.DataFrame, bars_ahead: int) -> pd.DataFrame:
    fut_close = bars["close"].shift(-bars_ahead)
    fut_spread_mean = bars["spread"].rolling(bars_ahead).mean().shift(-bars_ahead)
    out = events.copy()
    out["fwd_close"] = fut_close.reindex(out.index)
    out["fwd_spread"] = fut_spread_mean.reindex(out.index)
    price_diff = out["direction"] * (out["fwd_close"] - out["close"])
    out["signed_return_true_bp"] = (price_diff / out["close"]) * 10000
    out["net_signed_return_true_bp"] = ((price_diff - out["fwd_spread"]) / out["close"]) * 10000
    return out.dropna(subset=["fwd_close"])


def test_block(sub: pd.DataFrame, label: str) -> dict:
    n = len(sub)
    if n < 30:
        return {"label": label, "n": n, "note": "too few observations"}
    ret_bp = sub["signed_return_true_bp"].values
    net_bp = sub["net_signed_return_true_bp"].values
    fade_gross_bp = -ret_bp
    spread_bp = ret_bp - net_bp
    fade_net_bp = fade_gross_bp - spread_bp
    win = (sub["signed_return_true_bp"] > 0).astype(float)
    win_excess = (win - 0.5).values

    ret_boot = block_bootstrap_mean(list(ret_bp), block_size=max(1, min(10, n // 20)), n_bootstrap=1000)
    fade_net_boot = block_bootstrap_mean(list(fade_net_bp), block_size=max(1, min(10, n // 20)), n_bootstrap=1000)
    win_boot = block_bootstrap_mean(list(win_excess), block_size=max(1, min(10, n // 20)), n_bootstrap=1000)

    return {
        "label": label, "n": n,
        "win_rate": float(win.mean()), "win_rate_p": win_boot.p_value,
        "mean_signed_return_true_bp": float(ret_bp.mean()), "mean_signed_return_p": ret_boot.p_value,
        "fade_net_true_bp": float(fade_net_bp.mean()), "fade_net_p": fade_net_boot.p_value,
    }


def main() -> None:
    print(f"=== {PAIR} (FX_H49 pair-transfer, true-bp convention) ===")
    raw = load_range(PAIR, START, END)
    raw = drop_flat_bars(raw)
    bars = resample_5m(raw)
    events = build_streak_events(bars)
    print(f"  {len(events)} streak-confirmation events (streak length 3)")
    print(f"  reference: mean bar close = {bars['close'].mean():.3f}, mean spread = {bars['spread'].mean()*10000/bars['close'].mean():.4f} true-bp (pooled)")

    all_rows = []
    for horizon_role, h_min in HORIZONS_MIN.items():
        bars_ahead = h_min // BAR_MIN
        fx = forward_signed_return_true_bp(bars, events, bars_ahead)
        dev = fx[fx.index <= pd.Timestamp(DEV_END, tz="UTC")]
        val = fx[fx.index >= pd.Timestamp(VAL_START, tz="UTC")]
        for block_name, block_df in [("development", dev), ("validation", val)]:
            row = test_block(block_df, f"{block_name}_{horizon_role}")
            row.update({"pair": PAIR, "horizon_min": h_min, "horizon_role": horizon_role, "block": block_name})
            all_rows.append(row)
            print(f"  [{horizon_role}={h_min}m, {block_name}] n={row.get('n')} "
                  f"win_rate={row.get('win_rate', float('nan')):.4f} (p={row.get('win_rate_p', float('nan')):.3f}) "
                  f"signed_ret={row.get('mean_signed_return_true_bp', float('nan')):.3f}bp "
                  f"(p={row.get('mean_signed_return_p', float('nan')):.3f}) "
                  f"fade_net={row.get('fade_net_true_bp', float('nan')):.3f}bp "
                  f"(p={row.get('fade_net_p', float('nan')):.3f})")

    results = pd.DataFrame(all_rows)
    results.to_csv(OUT_DIR / "fx_h49_pair_transfer_usdjpy_results.csv", index=False)
    print(f"\nSaved {len(results)} rows to {OUT_DIR / 'fx_h49_pair_transfer_usdjpy_results.csv'}")


if __name__ == "__main__":
    main()
