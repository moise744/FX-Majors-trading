"""FX_H26 -- EUR/USD and GBP/USD extreme 15-minute move, conditioned on
the REAL bid/ask spread prevailing at the event bar's own close: does a
NARROW-spread extreme move (genuine, well-supported liquid price
discovery) show a different continuation/reversal tendency than a
WIDE-spread one (thin, stressed liquidity -- the same conditions this
project's own realistic-cost checks, e.g. FX_H3/H13, have repeatedly
found erase a gross statistical edge)?

Genuinely fresh conditioning variable, distinct from FX_H2 (which
conditioned the identical extreme-move construction on Dukascopy's own
broker-specific TICK-VOLUME proxy, not the real quoted spread) and from
FX_H13's own cost-check use of spread (there, spread was used only as a
COST to subtract from an already-closed candidate, never as a
conditioning/discrimination variable in its own right). Reuses the
already-built `build_signal`/`build_signal_with_spread` infrastructure
from FX_H2/FX_H3 verbatim -- no new date/session-boundary arithmetic
introduced, so no new synthetic boundary test is required.

Mechanism, both tested equally (Sec 45, name the loser): NARROW-spread
moves reflect deep, orderly liquidity supporting a genuine, still
-unfolding price shift (favoring CONTINUATION); WIDE-spread moves
reflect a genuinely thin, stressed, or news-shocked market in which the
move itself may be an artifact of temporarily consumed liquidity rather
than durable price discovery (favoring REVERSAL once normal two-sided
flow reasserts) -- neither direction, nor which spread regime carries
the effect, assumed in advance.

Primary output: for each spread tercile (computed within each block's
own event population, not from a fixed a-priori threshold), P(the
forward 15/30/60-minute return continues the extreme move's own
direction) tested against a null of 0.5 via block-bootstrap on the
centered binary match indicator.

Discovery-phase screen (RESEARCH_RULES.md Sec 58) -- NOT a formal pre-registered
hypothesis, no variant budget consumed. Development 2019-2022,
validation 2023-2025, EUR/USD and GBP/USD independently.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
import pandas as pd

from engine.corpus import load_range
from engine.features.significance import block_bootstrap_mean
from fx_h2_extreme_move_volume_confirmation import BLOCK_SIZE, EXTREME_DECILE, FORWARD_HORIZONS_MIN
from fx_h3_extreme_move_reversal_cost_check import build_signal_with_spread

FORWARD_HORIZONS = FORWARD_HORIZONS_MIN  # [15, 30, 60] minutes, in units of the 15-minute bar


def run_block(bars: pd.DataFrame, start: str, end: str, label: str):
    print(f"\n{'=' * 90}\n{label}\n{'=' * 90}")
    block = bars[(bars.index >= pd.Timestamp(start, tz="UTC")) & (bars.index <= pd.Timestamp(end, tz="UTC"))]
    valid = block.dropna(subset=["ret_z", "spread"])
    threshold = valid["ret_z"].abs().quantile(EXTREME_DECILE)
    events = valid[(valid["ret_z"].abs() >= threshold) & (valid["direction"] != 0)]
    if len(events) < 60:
        print("  too few events, skipping")
        return

    lo = events["spread"].quantile(1 / 3)
    hi = events["spread"].quantile(2 / 3)
    narrow = events[events["spread"] <= lo]
    wide = events[events["spread"] >= hi]

    log_close = np.log(block["close"])
    for name, sub in [("NARROW-spread", narrow), ("WIDE-spread", wide)]:
        print(f"  {name}: n={len(sub):,}")
        for h in FORWARD_HORIZONS:
            n_bars = h // 15  # 15-minute bars per horizon
            fwd = log_close.shift(-n_bars) - log_close
            sub_fwd = fwd.reindex(sub.index).dropna()
            e = sub.loc[sub_fwd.index]
            signed = sub_fwd * e["direction"]
            match = (signed > 0).astype(int)
            centered_match = (match - 0.5).tolist()
            res = block_bootstrap_mean(centered_match, block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
            p_continuation = res.point_estimate + 0.5
            sig = "SIGNIFICANT" if res.p_value < 0.05 else "not significant"
            print(f"    {h}m: n={len(signed):,}, P(continuation)={p_continuation:.3f}, "
                  f"p={res.p_value:.4f} [{sig}]")


def main(symbol: str):
    print(f"Loading {symbol} 1-minute corpus (2019-2025)...")
    m1 = load_range(symbol, "2019-01-01", "2025-12-31")
    bars = build_signal_with_spread(m1)

    run_block(bars, "2019-01-01", "2022-12-31", f"DEVELOPMENT block (2019-01-01..2022-12-31) -- {symbol}")
    run_block(bars, "2023-01-01", "2025-12-31", f"VALIDATION block (2023-01-01..2025-12-31) -- {symbol}")

    print(f"\n{'=' * 90}\nDiscovery-phase conclusion (not a formal hypothesis; no variant budget consumed)")
    print("=" * 90)


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--symbol", default="EURUSD")
    args = p.parse_args()
    main(args.symbol)
