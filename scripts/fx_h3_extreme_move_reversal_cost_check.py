"""FX_H3 -- realistic-cost check on the pooled (unconditioned across
volume terciles) extreme-move-reversal tendency already observed while
closing FX_H2. See reports/RESEARCH_LEDGER.md for the full disclosed
provenance (a direct follow-up on an already-observed pattern, not a
blind discovery) and reasoning. Discovery-phase / Question-C check
(RESEARCH_RULES.md Sec 47/91), budget-free.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
import pandas as pd

from engine.corpus import load_range
from engine.features.significance import block_bootstrap_mean
from fx_h2_extreme_move_volume_confirmation import BAR_MINUTES, BLOCK_SIZE, EXTREME_DECILE, build_signal


def build_signal_with_spread(m1: pd.DataFrame) -> pd.DataFrame:
    bars = build_signal(m1)
    # Real spread on the bar the position would be entered on (the event bar's own close) --
    # resample the underlying 1-minute spread the same way as price, taking the LAST value in
    # the bar (the spread prevailing at the moment of the event bar's own close).
    spread_resampled = m1["spread"].resample(f"{BAR_MINUTES}min", label="right", closed="left").last()
    bars["spread"] = spread_resampled.reindex(bars.index)
    return bars


def run_block(bars: pd.DataFrame, start: str, end: str, label: str):
    print(f"\n{'=' * 90}\n{label}\n{'=' * 90}")
    block = bars[(bars.index >= pd.Timestamp(start, tz="UTC")) & (bars.index <= pd.Timestamp(end, tz="UTC"))]
    valid = block.dropna(subset=["ret_z", "spread"])
    threshold = valid["ret_z"].abs().quantile(EXTREME_DECILE)
    events = valid[(valid["ret_z"].abs() >= threshold) & (valid["direction"] != 0)]
    print(f"  n extreme-move events (pooled, all volume terciles): {len(events):,}")
    print(f"  mean spread at entry: {events['spread'].mean():.6f}, median: {events['spread'].median():.6f}")

    log_close = np.log(block["close"])
    fwd = log_close.shift(-1) - log_close  # 1 bar = 15 minutes
    sub_fwd = fwd.reindex(events.index).dropna()
    e = events.loc[sub_fwd.index]

    gross_signed = sub_fwd * e["direction"]  # continuation-convention signed return
    fade_pnl = gross_signed * -1  # the reversal/fade trade's own gross P&L (positive = fade wins)
    net_signed = fade_pnl - e["spread"].reindex(sub_fwd.index)  # minus one round-turn real spread

    res_gross = block_bootstrap_mean(fade_pnl.tolist(), block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
    res_net = block_bootstrap_mean(net_signed.tolist(), block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)

    print(f"  GROSS fade return: n={len(gross_signed):,}, mean={res_gross.point_estimate:+.6f}, "
          f"p={res_gross.p_value:.4f} [{'SIGNIFICANT' if res_gross.p_value < 0.05 else 'not significant'}]")
    print(f"  NET (minus 1 round-turn real spread): mean={res_net.point_estimate:+.6f}, "
          f"p={res_net.p_value:.4f} [{'SIGNIFICANT' if res_net.p_value < 0.05 else 'not significant'}]")


def main(start: str, end: str, dev_end: str):
    print(f"Loading EUR/USD {start}..{end}...")
    m1 = load_range("EURUSD", start, end)
    bars = build_signal_with_spread(m1)

    run_block(bars, start, dev_end, f"DEVELOPMENT block ({start}..{dev_end})")
    val_start = str(pd.Timestamp(dev_end) + pd.Timedelta(days=1))[:10]
    run_block(bars, val_start, end, f"VALIDATION block ({val_start}..{end})")


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--start", default="2019-01-01")
    p.add_argument("--end", default="2025-12-31")
    p.add_argument("--dev-end", default="2022-12-31")
    args = p.parse_args()
    main(args.start, args.end, args.dev_end)
