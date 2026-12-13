"""FX_H43 -- USD/JPY extreme 15-minute move reversal, unconditioned:
FX_H2/H3's own already-established construction, applied fresh to a
third currency pair for the first time in this program. Not assumed to
transfer from EUR/USD -- USD/JPY is a genuinely distinct mechanism
family (carry-trade funding currency, periodic BOJ intervention risk).

See reports/RESEARCH_LEDGER.md for the full pre-registered mechanism,
named-loser reasoning, and falsification criterion (frozen before this
script was ever run).

Discovery-phase screen (RESEARCH_RULES.md Sec 58), budget-free. Development
2019-2022, validation 2023-2025. Labeled `OHLC`.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from engine.corpus import load_range
from engine.features.significance import block_bootstrap_mean
from fx_h2_extreme_move_volume_confirmation import BAR_MINUTES, BLOCK_SIZE, EXTREME_DECILE
from fx_h3_extreme_move_reversal_cost_check import build_signal_with_spread

import numpy as np
import pandas as pd

FORWARD_HORIZONS_MIN = [15, 30, 60]
DEV_START, DEV_END = "2019-01-01", "2022-12-31"
VAL_START, VAL_END = "2023-01-01", "2025-12-31"


def run_block(bars: pd.DataFrame, start: str, end: str, label: str):
    print(f"\n{'=' * 100}\nUSD/JPY -- {label}\n{'=' * 100}")
    block = bars[(bars.index >= pd.Timestamp(start, tz="UTC")) & (bars.index <= pd.Timestamp(end, tz="UTC"))]
    valid = block.dropna(subset=["ret_z", "spread"])
    threshold = valid["ret_z"].abs().quantile(EXTREME_DECILE)
    events = valid[(valid["ret_z"].abs() >= threshold) & (valid["direction"] != 0)]
    print(f"  n extreme-move events (pooled, unconditioned): {len(events):,}")

    log_close = np.log(block["close"])
    for h_min in FORWARD_HORIZONS_MIN:
        h_bars = max(1, h_min // BAR_MINUTES)
        fwd = log_close.shift(-h_bars) - log_close
        sub_fwd = fwd.reindex(events.index).dropna()
        e = events.loc[sub_fwd.index]
        continuation_signed = sub_fwd * e["direction"]
        fade_signed = continuation_signed * -1
        match = (fade_signed > 0).astype(float)
        match_centered = match - 0.5
        res_p = block_bootstrap_mean(match_centered.tolist(), block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
        res_mean = block_bootstrap_mean(fade_signed.tolist(), block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
        p_reversal = res_p.point_estimate + 0.5
        sig = "SIGNIFICANT" if res_p.p_value < 0.05 else "not significant"
        print(f"  horizon={h_min}m: n={len(sub_fwd):,} P(reversal)={p_reversal:.4f} "
              f"p={res_p.p_value:.4f} [{sig}]  mean_fade={res_mean.point_estimate:+.6f} "
              f"(p={res_mean.p_value:.4f})")

    # Realistic-cost check (15m, FX_H3's own convention), net of the corpus's own real spread.
    # IMPORTANT: `spread` is a raw price-unit quantity (e.g. yen for USD/JPY), but `fade` is a
    # LOG return. For EUR/USD/GBP/USD (price near 1.0-1.3) this distinction was numerically
    # invisible in FX_H2/H3's own original construction (raw price change approx equals log
    # return when price approx equals 1) -- for USD/JPY (price ~110-160) it is not, and
    # subtracting raw spread directly would overstate cost by roughly two orders of magnitude.
    # Converted to a log-return-equivalent via spread/close (a standard, accurate approximation
    # for spread << price) before subtracting -- caught and fixed here before any conclusion.
    fwd15 = log_close.shift(-1) - log_close
    sub_fwd = fwd15.reindex(events.index).dropna()
    e = events.loc[sub_fwd.index]
    fade = sub_fwd * e["direction"] * -1
    spread_log_equiv = (e["spread"] / e["close"]).reindex(sub_fwd.index)
    net = fade - spread_log_equiv
    res_gross = block_bootstrap_mean(fade.tolist(), block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
    res_net = block_bootstrap_mean(net.tolist(), block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
    print(f"\n  COST CHECK, 15m: gross mean={res_gross.point_estimate:+.6f} p={res_gross.p_value:.4f}  |  "
          f"net of real spread mean={res_net.point_estimate:+.6f} p={res_net.p_value:.4f} "
          f"[{'SIGNIFICANT' if res_net.p_value < 0.05 else 'not significant'}]")
    print(f"  mean spread (raw price units): {e['spread'].mean():.6f}, "
          f"mean spread (log-return-equivalent): {spread_log_equiv.mean():.8f}")


def main():
    print("Loading USD/JPY 2019-01-01..2025-12-31...")
    m1 = load_range("USDJPY", "2019-01-01", "2025-12-31")
    bars = build_signal_with_spread(m1)

    run_block(bars, DEV_START, DEV_END, f"DEVELOPMENT ({DEV_START}..{DEV_END})")
    run_block(bars, VAL_START, VAL_END, f"VALIDATION ({VAL_START}..{VAL_END})")


if __name__ == "__main__":
    main()
