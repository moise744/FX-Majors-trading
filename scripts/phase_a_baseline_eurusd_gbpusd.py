"""Phase A -- per-pair baseline, RESEARCH_RULES.md Sec 0.7.3.

Establishes what "no edge" looks like on EUR/USD and GBP/USD before any
conditional (Phase B) search begins: unconditional win rate, average
return, realized volatility, MAE, MFE (both hypothetical long and short),
time-to-MFE/time-to-stop (illustrative, not optimized), session-by-session
breakdown, and realistic transaction costs (the corpus's own real spread).

5-minute bars (resampled from the 1-minute corpus), horizons 5/15/60
minutes (1/3/12 five-minute bars), full 2015-2025 sample, split by session
(engine/features/sessions.py) and by half (first half vs second half of
the sample) as a basic stability check -- this is NOT a hypothesis test,
no significance claim is the point; the win-rate p-value vs 0.5 is
reported only as context for how far from 50/50 the raw unconditional
baseline sits.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine.corpus import load_range, drop_flat_bars  # noqa: E402
from engine.features.sessions import session_label  # noqa: E402
from engine.features.significance import block_bootstrap_mean  # noqa: E402

PAIRS = ["EURUSD", "GBPUSD"]
START, END = "2015-01-01", "2025-12-31"
HORIZONS_MIN = [5, 15, 60]  # in minutes; bars-ahead computed after resample
BAR_MIN = 5
OUT_DIR = ROOT / "reports" / "phase_a_baseline"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def resample_5m(df: pd.DataFrame) -> pd.DataFrame:
    o = df["open"].resample(f"{BAR_MIN}min").first()
    h = df["high"].resample(f"{BAR_MIN}min").max()
    l = df["low"].resample(f"{BAR_MIN}min").min()
    c = df["close"].resample(f"{BAR_MIN}min").last()
    v = df["volume"].resample(f"{BAR_MIN}min").sum()
    spr = df["spread"].resample(f"{BAR_MIN}min").mean()
    out = pd.DataFrame({"open": o, "high": h, "low": l, "close": c, "volume": v, "spread": spr}).dropna()
    return out[out["volume"] > 0]


def forward_excursions(df: pd.DataFrame, bars_ahead: int) -> pd.DataFrame:
    """For each bar t, over the window t+1..t+bars_ahead: max high, min low.
    Vectorized via a reversed rolling max/min (forward-looking window)."""
    rev_high = df["high"][::-1]
    rev_low = df["low"][::-1]
    roll_max_fwd = rev_high.rolling(bars_ahead, min_periods=bars_ahead).max()[::-1]
    roll_min_fwd = rev_low.rolling(bars_ahead, min_periods=bars_ahead).min()[::-1]
    # roll_max_fwd[t] currently = max(high[t-bars_ahead+1 .. t]) reversed = max(high[t..t+bars_ahead-1]).
    # We want max(high[t+1..t+bars_ahead]), i.e. shift by -1 relative to close[t].
    fut_max_high = roll_max_fwd.shift(-1)
    fut_min_low = roll_min_fwd.shift(-1)
    fut_close = df["close"].shift(-bars_ahead)

    out = pd.DataFrame(index=df.index)
    out["fwd_return"] = fut_close - df["close"]
    out["mfe_long"] = fut_max_high - df["close"]   # favorable excursion for a hypothetical long
    out["mae_long"] = df["close"] - fut_min_low     # adverse excursion for a hypothetical long
    out["session"] = session_label(df.index)
    out["spread"] = df["spread"]
    return out.dropna()


def summarize(sub: pd.DataFrame, label: str) -> dict:
    n = len(sub)
    if n < 30:
        return {"label": label, "n": n, "note": "too few observations"}
    win = (sub["fwd_return"] > 0).astype(float)
    win_excess = win - 0.5
    # Bootstrap cost is O(n_bootstrap * n); Phase A's own full-sample cells run to ~800k+ rows,
    # and the win-rate p-value here is context only (not the primary Phase A deliverable), so a
    # much smaller n_bootstrap than the default 3000 is used deliberately -- a systematic, order-
    # preserving subsample of large arrays first, per this program's own established precedent for
    # this exact performance issue, keeps the block-bootstrap's own temporal-block structure intact.
    if n > 50000:
        step = n // 50000
        sub_vals = win_excess.values[::step]
    else:
        sub_vals = win_excess.values
    boot = block_bootstrap_mean(list(sub_vals), block_size=max(1, min(20, len(sub_vals) // 20)), n_bootstrap=300)
    ret_bp = sub["fwd_return"] * 10000
    return {
        "label": label,
        "n": n,
        "win_rate": float(win.mean()),
        "win_rate_p_vs_50": boot.p_value,
        "mean_return_bp": float(ret_bp.mean()),
        "std_return_bp": float(ret_bp.std()),
        "mean_mfe_long_bp": float((sub["mfe_long"] * 10000).mean()),
        "mean_mae_long_bp": float((sub["mae_long"] * 10000).mean()),
        "mfe_mae_long_ratio": float((sub["mfe_long"].mean()) / (sub["mae_long"].mean())) if sub["mae_long"].mean() > 0 else float("nan"),
        "mean_mfe_short_bp": float((sub["mae_long"] * 10000).mean()),
        "mean_mae_short_bp": float((sub["mfe_long"] * 10000).mean()),
        "mfe_mae_short_ratio": float((sub["mae_long"].mean()) / (sub["mfe_long"].mean())) if sub["mfe_long"].mean() > 0 else float("nan"),
        "mean_spread_bp": float((sub["spread"] * 10000).mean()),
    }


def main() -> None:
    all_rows = []
    for pair in PAIRS:
        print(f"\n=== {pair} ===")
        raw = load_range(pair, START, END)
        raw = drop_flat_bars(raw)
        bars = resample_5m(raw)
        print(f"  {len(bars)} 5-minute bars, {bars.index.min()} .. {bars.index.max()}")

        midpoint = bars.index[len(bars) // 2]

        for h_min in HORIZONS_MIN:
            bars_ahead = h_min // BAR_MIN
            fx = forward_excursions(bars, bars_ahead)

            # Full sample
            row = summarize(fx, "full_sample")
            row.update({"pair": pair, "horizon_min": h_min, "session": "all", "half": "full"})
            all_rows.append(row)

            # By half (basic stability check)
            for half_name, half_df in [("first_half", fx[fx.index < midpoint]), ("second_half", fx[fx.index >= midpoint])]:
                row = summarize(half_df, half_name)
                row.update({"pair": pair, "horizon_min": h_min, "session": "all", "half": half_name})
                all_rows.append(row)

            # By session
            for sess in ["tokyo", "london", "new_york", "off_hours"]:
                sess_df = fx[fx["session"] == sess]
                row = summarize(sess_df, sess)
                row.update({"pair": pair, "horizon_min": h_min, "session": sess, "half": "full"})
                all_rows.append(row)

    results = pd.DataFrame(all_rows)
    results.to_csv(OUT_DIR / "phase_a_baseline_results.csv", index=False)
    print(f"\nSaved {len(results)} rows to {OUT_DIR / 'phase_a_baseline_results.csv'}")

    print("\n=== Full-sample summary (all sessions pooled) ===")
    full = results[(results["session"] == "all") & (results["half"] == "full")]
    for _, r in full.iterrows():
        print(f"  {r['pair']} {r['horizon_min']}m: n={r['n']:.0f} win_rate={r['win_rate']:.4f} "
              f"(p={r['win_rate_p_vs_50']:.3f}) mean_ret={r['mean_return_bp']:.3f}bp "
              f"MFE_long={r['mean_mfe_long_bp']:.2f}bp MAE_long={r['mean_mae_long_bp']:.2f}bp "
              f"ratio={r['mfe_mae_long_ratio']:.3f} spread={r['mean_spread_bp']:.2f}bp")


if __name__ == "__main__":
    main()
