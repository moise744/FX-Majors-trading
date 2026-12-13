"""FX_H41 -- EUR/USD and GBP/USD London-range/NY-open breakout fade
(FX_H23's own already-established, MARGINAL mechanism), conditioned on
asset-manager CFTC COT positioning EXTREMITY (FX_H28's own
infrastructure): does GBP/USD's just-found (FX_H40) asset-manager-
crowding-dampens-reversal pattern generalize to a structurally
different base mechanism (daily-resolution session-transition liquidity,
not 15-minute volatility-extreme reversal)?

See reports/RESEARCH_LEDGER.md for the full pre-registered mechanism,
named-loser reasoning, and falsification criterion (frozen before this
script was ever run).

Discovery-phase screen (RESEARCH_RULES.md Sec 58), budget-free. Development
2019-2022, validation 2023-2025, EUR/USD and GBP/USD independently.
Labeled `OHLC+COT`.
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
from fx_h28_assetmgr_cot_positioning_probability import load_cot

DEV_START, DEV_END = "2019-01-01", "2022-12-31"
VAL_START, VAL_END = "2023-01-01", "2025-12-31"


def tag_with_cot(events: pd.DataFrame, cot: pd.DataFrame) -> pd.DataFrame:
    """Causal as-of join, identical technique to FX_H39/H40's own already-
    verified version."""
    ev = events.sort_index().copy()
    assert ev.index.is_monotonic_increasing, "event index not sorted"
    assert not ev.index.duplicated().any(), "duplicate event timestamps"

    cot_sorted = cot.sort_values("effective_date").copy()
    cot_sorted["eff_ts"] = pd.to_datetime(cot_sorted["effective_date"]).dt.tz_localize("UTC")
    assert cot_sorted["eff_ts"].is_monotonic_increasing, "COT effective_date not sorted"

    ev_reset = ev.reset_index()
    ts_col = ev_reset.columns[0]
    ev_reset = ev_reset.rename(columns={ts_col: "ts"})
    merged = pd.merge_asof(
        ev_reset,
        cot_sorted[["eff_ts", "am_z"]],
        left_on="ts", right_on="eff_ts", direction="backward",
    )
    merged = merged.set_index("ts")
    return merged.dropna(subset=["am_z"])


def run_block(full: pd.DataFrame, cot: pd.DataFrame, start: str, end: str, label: str, pair: str):
    print(f"\n{'=' * 100}\n{pair} -- {label}\n{'=' * 100}")
    block = full[(full.index >= pd.Timestamp(start, tz="UTC")) & (full.index <= pd.Timestamp(end, tz="UTC"))]
    labeled = build_labeled(block)
    marked = find_breakouts(labeled)
    events = marked[marked["break_dir"] != 0].copy()
    print(f"  n breakout events: {len(events):,} ({(events['break_dir']==1).sum():,} up, "
          f"{(events['break_dir']==-1).sum():,} down)")
    if len(events) < 20:
        print("  too few events, skipping")
        return

    tagged = tag_with_cot(events, cot)
    print(f"  n events with a valid COT tag: {len(tagged):,}")
    if len(tagged) < 20:
        print("  too few tagged events, skipping")
        return

    tagged["abs_am_z"] = tagged["am_z"].abs()
    lo = tagged["abs_am_z"].quantile(1 / 3)
    hi = tagged["abs_am_z"].quantile(2 / 3)

    log_close = np.log(block["close"])
    for name, mask in [
        ("NEUTRAL (low |am_z|)", tagged["abs_am_z"] <= lo),
        ("CROWDED (high |am_z|)", tagged["abs_am_z"] >= hi),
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
    for pair, symbol in [("EUR/USD", "EURUSD"), ("GBP/USD", "GBPUSD")]:
        print(f"\n\n{'#' * 100}\nLoading {pair} ({symbol})...\n{'#' * 100}")
        full = load_range(symbol, "2019-01-01", "2025-12-31")
        cot = load_cot(symbol)
        print(f"  n COT reports with valid am_z: {len(cot):,}")

        run_block(full, cot, DEV_START, DEV_END, f"DEVELOPMENT ({DEV_START}..{DEV_END})", pair)
        run_block(full, cot, VAL_START, VAL_END, f"VALIDATION ({VAL_START}..{VAL_END})", pair)


if __name__ == "__main__":
    main()
