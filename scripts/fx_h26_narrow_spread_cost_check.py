"""FX_H26 -- immediate follow-up cost check on the NARROW-spread subset
specifically. The underlying pooled extreme-move-reversal tendency was
already tested for realistic cost at FX_H3 and REJECTED (decisively
below the real spread). This asks a genuinely new, independently
-motivated question: since the NARROW-spread subset costs less to
trade BY DEFINITION (its own selection criterion is a below-median real
spread at entry), does fading it specifically survive realistic cost
where the unconditioned pooled population did not?
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
import pandas as pd

from engine.corpus import load_range
from engine.features.significance import block_bootstrap_mean
from fx_h2_extreme_move_volume_confirmation import BLOCK_SIZE, EXTREME_DECILE
from fx_h3_extreme_move_reversal_cost_check import build_signal_with_spread

HORIZON_MIN = 15  # the shortest, most cost-sensitive horizon


def run_block(bars: pd.DataFrame, start: str, end: str, label: str):
    print(f"\n{'=' * 90}\n{label}\n{'=' * 90}")
    block = bars[(bars.index >= pd.Timestamp(start, tz="UTC")) & (bars.index <= pd.Timestamp(end, tz="UTC"))]
    valid = block.dropna(subset=["ret_z", "spread"])
    threshold = valid["ret_z"].abs().quantile(EXTREME_DECILE)
    events = valid[(valid["ret_z"].abs() >= threshold) & (valid["direction"] != 0)]

    lo = events["spread"].quantile(1 / 3)
    narrow = events[events["spread"] <= lo]
    print(f"  n NARROW-spread events: {len(narrow):,}")
    print(f"  mean spread at entry: {narrow['spread'].mean():.6f}")

    log_close = np.log(block["close"])
    fwd = log_close.shift(-1) - log_close  # 1 bar = 15 minutes
    sub_fwd = fwd.reindex(narrow.index).dropna()
    e = narrow.loc[sub_fwd.index]

    gross_signed = sub_fwd * e["direction"]
    fade_pnl = gross_signed * -1  # the fade trade's own gross P&L (positive = fade wins)
    net_signed = fade_pnl - e["spread"].reindex(sub_fwd.index)  # minus one round-turn real spread

    res_gross = block_bootstrap_mean(fade_pnl.tolist(), block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
    res_net = block_bootstrap_mean(net_signed.tolist(), block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
    print(f"  GROSS fade return: mean={res_gross.point_estimate:+.6f}, p={res_gross.p_value:.4f} "
          f"[{'SIGNIFICANT' if res_gross.p_value < 0.05 else 'not significant'}]")
    print(f"  NET (minus 1 round-turn real spread): mean={res_net.point_estimate:+.6f}, "
          f"p={res_net.p_value:.4f} [{'SIGNIFICANT' if res_net.p_value < 0.05 else 'not significant'}]")
    win_rate = (net_signed > 0).mean()
    print(f"  net win rate: {win_rate:.3f}")


def main(symbol: str):
    print(f"Loading {symbol} 1-minute corpus (2019-2025)...")
    m1 = load_range(symbol, "2019-01-01", "2025-12-31")
    bars = build_signal_with_spread(m1)

    run_block(bars, "2019-01-01", "2022-12-31", f"DEVELOPMENT block -- {symbol}")
    run_block(bars, "2023-01-01", "2025-12-31", f"VALIDATION block -- {symbol}")


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--symbol", default="EURUSD")
    args = p.parse_args()
    main(args.symbol)
