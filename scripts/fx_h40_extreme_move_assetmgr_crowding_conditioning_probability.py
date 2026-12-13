"""FX_H40 -- EUR/USD and GBP/USD extreme 15-minute move reversal
(FX_H2/H3's own already-established, cost-rejected mechanism),
conditioned on asset-manager CFTC COT positioning EXTREMITY (FX_H28's
own already-built infrastructure): a genuinely different participant
class from FX_H39's own leveraged-fund conditioning (NULL, cross-block
ordering reversal on both pairs), not a variant of the same recipe.

See reports/RESEARCH_LEDGER.md for the full pre-registered mechanism
(genuinely two-sided: INFORMED-DAMPENS-REVERSAL vs. CROWDING-AMPLIFIES-
REVERSAL-EVEN-FOR-REAL-MONEY), named-loser reasoning, and falsification
criterion (frozen before this script was ever run).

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
from fx_h2_extreme_move_volume_confirmation import BAR_MINUTES, BLOCK_SIZE, EXTREME_DECILE
from fx_h3_extreme_move_reversal_cost_check import build_signal_with_spread
from fx_h28_assetmgr_cot_positioning_probability import load_cot

FORWARD_HORIZONS_MIN = [15, 30, 60]
DEV_START, DEV_END = "2019-01-01", "2022-12-31"
VAL_START, VAL_END = "2023-01-01", "2025-12-31"


def tag_with_cot(events: pd.DataFrame, cot: pd.DataFrame) -> pd.DataFrame:
    """Causal as-of join: identical logic to FX_H39's own already-verified
    version, only the z-score column name differs (am_z, not lev_z)."""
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


def run_block(bars: pd.DataFrame, cot: pd.DataFrame, start: str, end: str, label: str, pair: str):
    print(f"\n{'=' * 100}\n{pair} -- {label}\n{'=' * 100}")
    block = bars[(bars.index >= pd.Timestamp(start, tz="UTC")) & (bars.index <= pd.Timestamp(end, tz="UTC"))]
    valid = block.dropna(subset=["ret_z", "spread"])
    threshold = valid["ret_z"].abs().quantile(EXTREME_DECILE)
    events = valid[(valid["ret_z"].abs() >= threshold) & (valid["direction"] != 0)].copy()
    print(f"  n extreme-move events (pooled, unconditioned): {len(events):,}")

    tagged = tag_with_cot(events, cot)
    print(f"  n events with a valid COT tag: {len(tagged):,}")
    if len(tagged) < 30:
        print("  too few tagged events, skipping")
        return

    tagged["abs_am_z"] = tagged["am_z"].abs()
    lo = tagged["abs_am_z"].quantile(1 / 3)
    hi = tagged["abs_am_z"].quantile(2 / 3)

    log_close = np.log(block["close"])
    for name, mask in [
        ("NEUTRAL (low |am_z|)", tagged["abs_am_z"] <= lo),
        ("MID", (tagged["abs_am_z"] > lo) & (tagged["abs_am_z"] < hi)),
        ("CROWDED (high |am_z|)", tagged["abs_am_z"] >= hi),
    ]:
        sub = tagged.loc[mask]
        print(f"\n  --- {name} (n={len(sub):,}) ---")
        for h_min in FORWARD_HORIZONS_MIN:
            h_bars = max(1, h_min // BAR_MINUTES)
            fwd = log_close.shift(-h_bars) - log_close
            sub_fwd = fwd.reindex(sub.index).dropna()
            e = sub.loc[sub_fwd.index]
            if len(sub_fwd) < 20:
                print(f"    horizon={h_min}m: too few obs, skipping")
                continue
            continuation_signed = sub_fwd * e["direction"]
            fade_signed = continuation_signed * -1
            match = (fade_signed > 0).astype(float)
            match_centered = match - 0.5
            res_p = block_bootstrap_mean(match_centered.tolist(), block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
            res_mean = block_bootstrap_mean(fade_signed.tolist(), block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
            p_reversal = res_p.point_estimate + 0.5
            sig = "SIGNIFICANT" if res_p.p_value < 0.05 else "not significant"
            print(f"    horizon={h_min}m: n={len(sub_fwd):,} P(reversal)={p_reversal:.4f} "
                  f"p={res_p.p_value:.4f} [{sig}]  mean_fade={res_mean.point_estimate:+.6f} "
                  f"(p={res_mean.p_value:.4f})")

    # Cost check on the CROWDED tercile at 15m, matching FX_H3/H39's own convention.
    crowded = tagged.loc[tagged["abs_am_z"] >= hi]
    fwd15 = log_close.shift(-1) - log_close
    sub_fwd = fwd15.reindex(crowded.index).dropna()
    e = crowded.loc[sub_fwd.index]
    if len(sub_fwd) >= 20:
        fade = sub_fwd * e["direction"] * -1
        net = fade - e["spread"].reindex(sub_fwd.index)
        res_gross = block_bootstrap_mean(fade.tolist(), block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
        res_net = block_bootstrap_mean(net.tolist(), block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
        print(f"\n  CROWDED tercile, 15m, cost check: gross mean={res_gross.point_estimate:+.6f} "
              f"p={res_gross.p_value:.4f}  |  net of real spread mean={res_net.point_estimate:+.6f} "
              f"p={res_net.p_value:.4f} "
              f"[{'SIGNIFICANT' if res_net.p_value < 0.05 else 'not significant'}]")

    # Also a NEUTRAL-tercile cost check -- FX_H39 found NEUTRAL was the stronger tercile in
    # development on both pairs, so it deserves the same cost scrutiny, not only CROWDED.
    neutral = tagged.loc[tagged["abs_am_z"] <= lo]
    sub_fwd_n = fwd15.reindex(neutral.index).dropna()
    e_n = neutral.loc[sub_fwd_n.index]
    if len(sub_fwd_n) >= 20:
        fade_n = sub_fwd_n * e_n["direction"] * -1
        net_n = fade_n - e_n["spread"].reindex(sub_fwd_n.index)
        res_gross_n = block_bootstrap_mean(fade_n.tolist(), block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
        res_net_n = block_bootstrap_mean(net_n.tolist(), block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
        print(f"  NEUTRAL tercile, 15m, cost check: gross mean={res_gross_n.point_estimate:+.6f} "
              f"p={res_gross_n.p_value:.4f}  |  net of real spread mean={res_net_n.point_estimate:+.6f} "
              f"p={res_net_n.p_value:.4f} "
              f"[{'SIGNIFICANT' if res_net_n.p_value < 0.05 else 'not significant'}]")


def main():
    for pair, symbol in [("EUR/USD", "EURUSD"), ("GBP/USD", "GBPUSD")]:
        print(f"\n\n{'#' * 100}\nLoading {pair} ({symbol})...\n{'#' * 100}")
        m1 = load_range(symbol, "2019-01-01", "2025-12-31")
        bars = build_signal_with_spread(m1)
        cot = load_cot(symbol)
        print(f"  n COT reports with valid am_z: {len(cot):,}")

        run_block(bars, cot, DEV_START, DEV_END, f"DEVELOPMENT ({DEV_START}..{DEV_END})", pair)
        run_block(bars, cot, VAL_START, VAL_END, f"VALIDATION ({VAL_START}..{VAL_END})", pair)


if __name__ == "__main__":
    main()
