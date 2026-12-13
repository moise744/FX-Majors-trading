"""FX_H42 -- EUR/USD and GBP/USD London-range/NY-open breakout fade
(FX_H23's own already-established, MARGINAL mechanism), conditioned on
DXY's own trailing 20-day REALIZED VOLATILITY regime -- a genuinely
fresh combination: a data source already used standalone at FX_H29
(lagged return sign, not volatility), paired with a base mechanism that
has had only one prior conditioning attempt (FX_H41, asset-manager
crowding, NULL/underpowered).

See reports/RESEARCH_LEDGER.md for the full pre-registered mechanism,
named-loser reasoning, and falsification criterion (frozen before this
script was ever run).

Discovery-phase screen (RESEARCH_RULES.md Sec 58), budget-free. Development
2019-2022, validation 2023-2025, EUR/USD and GBP/USD independently.
Labeled `OHLC+DXY`.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
import pandas as pd

from engine.corpus import load_range
from engine.features.significance import block_bootstrap_mean
from fx_h23_london_range_ny_breakout import BLOCK_SIZE, FORWARD_HORIZONS_MIN, build_labeled, find_breakouts

DXY_PATH = Path(r"C:\Users\USER\Desktop\MNQ-Futures-trading\data\dxy\dxy_daily_full_history.csv")
DEV_START, DEV_END = "2019-01-01", "2022-12-31"
VAL_START, VAL_END = "2023-01-01", "2025-12-31"
VOL_WINDOW = 20


def load_dxy_vol() -> pd.DataFrame:
    df = pd.read_csv(DXY_PATH, parse_dates=["date"])
    df["date"] = pd.to_datetime(df["date"], utc=True).dt.tz_convert(None).dt.normalize()
    df = df.drop_duplicates(subset="date").sort_values("date").reset_index(drop=True)
    df["dxy_ret"] = np.log(df["dxy_close"] / df["dxy_close"].shift(1))
    # Realized volatility using the VOL_WINDOW returns ending at (and including) this row's
    # own close -- genuinely known as of this date's own close, no lookahead within the window.
    df["dxy_vol"] = df["dxy_ret"].rolling(VOL_WINDOW, min_periods=VOL_WINDOW).std()
    return df.dropna(subset=["dxy_vol"])


def tag_with_dxy_vol(events: pd.DataFrame, dxy: pd.DataFrame) -> pd.DataFrame:
    """Causal as-of join with an explicit one-full-day buffer, matching
    FX_H29's own established discipline: each event is tagged with the
    most recent DXY reading STRICTLY BEFORE the event's own NY calendar
    date, never same-day."""
    ev = events.sort_index().copy()
    assert ev.index.is_monotonic_increasing, "event index not sorted"
    assert not ev.index.duplicated().any(), "duplicate event timestamps"

    dxy_sorted = dxy.sort_values("date").copy()
    # Buffer: shift each DXY reading's own "eligible as-of" timestamp to the END of that
    # calendar date (23:59:59.999 UTC) so an event occurring on that SAME date never matches
    # it -- only events on a strictly later date can. This directly enforces the one-full-day
    # buffer via merge_asof's own backward-direction semantics.
    dxy_sorted["eligible_from"] = dxy_sorted["date"] + pd.Timedelta(days=1)
    dxy_sorted["eligible_from"] = dxy_sorted["eligible_from"].dt.tz_localize("UTC")
    assert dxy_sorted["eligible_from"].is_monotonic_increasing, "DXY eligible_from not sorted"

    ev_reset = ev.reset_index()
    ts_col = ev_reset.columns[0]
    ev_reset = ev_reset.rename(columns={ts_col: "ts"})
    merged = pd.merge_asof(
        ev_reset,
        dxy_sorted[["eligible_from", "dxy_vol"]],
        left_on="ts", right_on="eligible_from", direction="backward",
    )
    merged = merged.set_index("ts")
    return merged.dropna(subset=["dxy_vol"])


def run_block(full: pd.DataFrame, dxy: pd.DataFrame, start: str, end: str, label: str, pair: str):
    print(f"\n{'=' * 100}\n{pair} -- {label}\n{'=' * 100}")
    block = full[(full.index >= pd.Timestamp(start, tz="UTC")) & (full.index <= pd.Timestamp(end, tz="UTC"))]
    labeled = build_labeled(block)
    marked = find_breakouts(labeled)
    events = marked[marked["break_dir"] != 0].copy()
    print(f"  n breakout events: {len(events):,}")
    if len(events) < 20:
        print("  too few events, skipping")
        return

    tagged = tag_with_dxy_vol(events, dxy)
    print(f"  n events with a valid DXY-vol tag: {len(tagged):,}")
    if len(tagged) < 20:
        print("  too few tagged events, skipping")
        return

    lo = tagged["dxy_vol"].quantile(1 / 3)
    hi = tagged["dxy_vol"].quantile(2 / 3)

    log_close = np.log(block["close"])
    for name, mask in [
        ("LOW DXY-vol", tagged["dxy_vol"] <= lo),
        ("HIGH DXY-vol", tagged["dxy_vol"] >= hi),
    ]:
        sub = tagged.loc[mask]
        print(f"\n  --- {name} (n={len(sub):,}) ---")
        for h_min in FORWARD_HORIZONS_MIN:
            fwd = log_close.shift(-h_min) - log_close
            sub_fwd = fwd.reindex(sub.index).dropna()
            e = sub.loc[sub_fwd.index]
            if len(sub_fwd) < 20:
                print(f"    horizon={h_min}m: too few obs, skipping")
                continue
            continuation_signed = sub_fwd * e["break_dir"]
            fade_signed = continuation_signed * -1
            match = (fade_signed > 0).astype(float)
            match_centered = match - 0.5
            res_p = block_bootstrap_mean(match_centered.tolist(), block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
            res_mean = block_bootstrap_mean(fade_signed.tolist(), block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
            p_fade = res_p.point_estimate + 0.5
            sig = "SIGNIFICANT" if res_p.p_value < 0.05 else "not significant"
            print(f"    horizon={h_min}m: n={len(sub_fwd):,} P(fade)={p_fade:.4f} "
                  f"p={res_p.p_value:.4f} [{sig}]  mean_fade={res_mean.point_estimate:+.6f} "
                  f"(p={res_mean.p_value:.4f})")


def main():
    dxy = load_dxy_vol()
    print(f"DXY rows with valid dxy_vol: {len(dxy):,}")
    for pair, symbol in [("EUR/USD", "EURUSD"), ("GBP/USD", "GBPUSD")]:
        print(f"\n\n{'#' * 100}\nLoading {pair} ({symbol})...\n{'#' * 100}")
        full = load_range(symbol, "2019-01-01", "2025-12-31")

        run_block(full, dxy, DEV_START, DEV_END, f"DEVELOPMENT ({DEV_START}..{DEV_END})", pair)
        run_block(full, dxy, VAL_START, VAL_END, f"VALIDATION ({VAL_START}..{VAL_END})", pair)


if __name__ == "__main__":
    main()
