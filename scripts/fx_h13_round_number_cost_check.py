"""FX_H13 -- realistic-cost check on the round-number-crossing rejection
tendency (both EUR/USD and GBP/USD, both showing a genuine, decisive
two-gate statistical pass at v22.13-scale magnitude, per the sibling
program's own established vocabulary for this exact shape). Discovery
-phase / Question-C check (RESEARCH_RULES.md Sec 47/91), budget-free.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
import pandas as pd

from engine.corpus import load_range
from engine.features.significance import block_bootstrap_mean
from fx_h13_round_number_crossing_probability import BLOCK_SIZE, find_crossings

HORIZON_MIN = 15  # the shortest, most cost-sensitive horizon tested


def run_block(events: pd.DataFrame, m1: pd.DataFrame, start: str, end: str, label: str):
    print(f"\n{'=' * 90}\n{label}\n{'=' * 90}")
    block = events[(events.index >= pd.Timestamp(start, tz="UTC")) & (events.index <= pd.Timestamp(end, tz="UTC"))]
    if len(block) < 200:
        print("  too few obs, skipping")
        return
    spread_at_entry = m1["spread"].reindex(block.index)
    print(f"  n events: {len(block):,}")
    print(f"  mean spread at entry: {spread_at_entry.mean():.6f}, median: {spread_at_entry.median():.6f}")

    fade_direction = -block["direction"]  # fade the crossing (the rejection account's own trade)
    gross_signed = block[f"fwd_{HORIZON_MIN}m"] * fade_direction
    net_signed = gross_signed - spread_at_entry

    res_gross = block_bootstrap_mean(gross_signed.tolist(), block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
    res_net = block_bootstrap_mean(net_signed.dropna().tolist(), block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
    print(f"  GROSS fade return ({HORIZON_MIN}m): mean={res_gross.point_estimate:+.6f}, "
          f"p={res_gross.p_value:.4f} [{'SIGNIFICANT' if res_gross.p_value < 0.05 else 'not significant'}]")
    print(f"  NET (minus 1 round-turn real spread): mean={res_net.point_estimate:+.6f}, "
          f"p={res_net.p_value:.4f} [{'SIGNIFICANT' if res_net.p_value < 0.05 else 'not significant'}]")


def main(symbol: str):
    print(f"Loading {symbol} 1-minute corpus (2019-2025)...")
    m1 = load_range(symbol, "2019-01-01", "2025-12-31")
    m1v = m1[m1["volume"] > 0]

    events = find_crossings(m1v)
    print(f"Total round-number crossing events: {len(events):,}")

    run_block(events, m1, "2019-01-01", "2022-12-31", f"DEVELOPMENT block -- {symbol}")
    run_block(events, m1, "2023-01-01", "2025-12-31", f"VALIDATION block -- {symbol}")


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--symbol", default="EURUSD")
    args = p.parse_args()
    main(args.symbol)
