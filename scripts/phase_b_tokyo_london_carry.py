"""Phase B -- Tokyo session -> London-open momentum carry, EUR/USD and GBP/USD.

Implements `reports/PHASE_B_TOKYO_LONDON_CARRY_PREREGISTRATION.md` in full.
CRITICAL: Tokyo(date D) is paired with London(date D+1), verified via a
causal-safety timestamp check before any real result is trusted -- see
the pre-registration's own §1 for why the naive same-date pairing would
be wrong.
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
from phase_a_baseline_eurusd_gbpusd import resample_5m  # noqa: E402

PAIRS = ["EURUSD", "GBPUSD"]
START, END = "2015-01-01", "2025-12-31"
DEV_END = "2020-12-31"
VAL_START = "2021-01-01"
HORIZONS_MIN = {"primary": 60, "secondary": 15}
BAR_MIN = 5
OUT_DIR = ROOT / "reports" / "phase_a_baseline"


def build_daily_tokyo_london(bars: pd.DataFrame) -> pd.DataFrame:
    """Returns a per-UTC-date DataFrame: tokyo_return (that date's own
    Tokyo session), and london_return_15/60 (the immediately FOLLOWING
    date's own London-session opening window) -- the Tokyo(D)->London(D+1)
    pairing verified in the pre-registration."""
    sess = session_label(bars.index)
    df = bars.copy()
    df["session"] = sess
    df["utc_date"] = df.index.date

    tokyo = df[df["session"] == "tokyo"]
    tokyo_daily = tokyo.groupby("utc_date").agg(
        tokyo_open=("open", "first"), tokyo_close=("close", "last"), tokyo_n=("close", "size"))
    tokyo_daily["tokyo_return"] = tokyo_daily["tokyo_close"] - tokyo_daily["tokyo_open"]

    london = df[df["session"] == "london"].sort_index()
    london_daily_rows = []
    for date, grp in london.groupby("utc_date"):
        if len(grp) < 13:
            continue
        first_open = grp["open"].iloc[0]
        c15 = grp["close"].iloc[2]   # 3 bars in = 15 minutes
        c60 = grp["close"].iloc[11]  # 12 bars in = 60 minutes
        s15 = grp["spread"].iloc[0:3].mean()
        s60 = grp["spread"].iloc[0:12].mean()
        london_daily_rows.append({"utc_date": date, "london_open": first_open,
                                   "london_ret_15": c15 - first_open, "london_ret_60": c60 - first_open,
                                   "london_spread_15": s15, "london_spread_60": s60})
    london_daily = pd.DataFrame(london_daily_rows).set_index("utc_date")

    # Causal-safety verification: Tokyo(D) must genuinely precede London(D+1)'s own first bar.
    common_dates = sorted(set(tokyo_daily.index) & set(pd.to_datetime(london_daily.index).date))
    checked = 0
    violations = 0
    for d in common_dates[:200]:
        tokyo_last_ts = tokyo[tokyo["utc_date"] == d].index[-1]
        next_d_bars = london[london["utc_date"] == (pd.Timestamp(d) + pd.Timedelta(days=1)).date()]
        if len(next_d_bars) == 0:
            continue
        london_first_ts = next_d_bars.index[0]
        checked += 1
        if not (tokyo_last_ts < london_first_ts):
            violations += 1
    print(f"  [causal-safety check] {checked} date-pairs checked, {violations} violations "
          f"(Tokyo(D)'s own last bar must precede London(D+1)'s own first bar)")
    if violations > 0:
        raise RuntimeError(f"Causal-safety check FAILED: {violations}/{checked} violations -- refusing to trust results.")

    # Build the actual Tokyo(D) -> London(D+1) join.
    tokyo_shifted = tokyo_daily.copy()
    tokyo_shifted.index = pd.to_datetime(tokyo_shifted.index) + pd.Timedelta(days=1)
    tokyo_shifted.index = tokyo_shifted.index.date

    joined = tokyo_shifted.join(london_daily, how="inner")
    return joined.dropna()


def test_block(joined: pd.DataFrame, h_min: int, label: str) -> dict:
    col_ret = f"london_ret_{h_min}"
    col_spr = f"london_spread_{h_min}"
    n = len(joined)
    if n < 30:
        return {"label": label, "n": n, "note": "too few observations"}

    tokyo_sign = np.sign(joined["tokyo_return"])
    signed_ret = tokyo_sign * joined[col_ret]  # continuation-signed
    signed_ret_bp = (signed_ret * 10000).values
    net_signed_ret_bp = ((signed_ret - joined[col_spr]) * 10000).values
    win = (signed_ret > 0).astype(float)
    win_excess = (win - 0.5).values

    ret_boot = block_bootstrap_mean(list(signed_ret_bp), block_size=max(1, min(10, n // 20)), n_bootstrap=1000)
    net_boot = block_bootstrap_mean(list(net_signed_ret_bp), block_size=max(1, min(10, n // 20)), n_bootstrap=1000)
    win_boot = block_bootstrap_mean(list(win_excess), block_size=max(1, min(10, n // 20)), n_bootstrap=1000)

    return {
        "label": label, "n": n,
        "win_rate": float(win.mean()), "win_rate_p": win_boot.p_value,
        "mean_signed_return_bp": float(signed_ret_bp.mean()), "mean_signed_return_p": ret_boot.p_value,
        "net_mean_signed_return_bp": float(net_signed_ret_bp.mean()), "net_mean_signed_return_p": net_boot.p_value,
        "mean_spread_bp": float((joined[col_spr] * 10000).mean()),
    }


def main() -> None:
    all_rows = []
    for pair in PAIRS:
        print(f"\n=== {pair} ===")
        raw = load_range(pair, START, END)
        raw = drop_flat_bars(raw)
        bars = resample_5m(raw)

        joined = build_daily_tokyo_london(bars)
        print(f"  {len(joined)} Tokyo(D)->London(D+1) day-pairs, "
              f"{pd.Timestamp(min(joined.index))}..{pd.Timestamp(max(joined.index))}")

        dev = joined[pd.to_datetime(pd.Series(joined.index)).values <= pd.Timestamp(DEV_END)]
        val = joined[pd.to_datetime(pd.Series(joined.index)).values >= pd.Timestamp(VAL_START)]

        for horizon_role, h_min in HORIZONS_MIN.items():
            for block_name, block_df in [("development", dev), ("validation", val)]:
                row = test_block(block_df, h_min, f"{block_name}_{horizon_role}")
                row.update({"pair": pair, "horizon_min": h_min, "horizon_role": horizon_role, "block": block_name})
                all_rows.append(row)
                print(f"  [{horizon_role}={h_min}m, {block_name}] n={row.get('n')} "
                      f"win_rate={row.get('win_rate', float('nan')):.4f} (p={row.get('win_rate_p', float('nan')):.3f}) "
                      f"signed_ret={row.get('mean_signed_return_bp', float('nan')):.3f}bp "
                      f"(p={row.get('mean_signed_return_p', float('nan')):.3f}) "
                      f"net={row.get('net_mean_signed_return_bp', float('nan')):.3f}bp "
                      f"(p={row.get('net_mean_signed_return_p', float('nan')):.3f})")

    results = pd.DataFrame(all_rows)
    results.to_csv(OUT_DIR / "phase_b_tokyo_london_carry_results.csv", index=False)
    print(f"\nSaved {len(results)} rows to {OUT_DIR / 'phase_b_tokyo_london_carry_results.csv'}")


if __name__ == "__main__":
    main()
