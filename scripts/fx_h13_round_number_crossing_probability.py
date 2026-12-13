"""FX_H13 -- EUR/USD and GBP/USD round-number ("psychological") price
level crossings: continuation vs. rejection.

Genuinely fresh mechanism family (candle/range structure via a fixed
price grid), never tested in this program before -- FX_H4 tested a
prior-DAY's own level (an actual traded extreme); FX_H12 tested a
prior-WEEK's own level; neither uses a fixed, a-priori price grid
independent of any traded history. Mirrors the sibling MNQ program's
own already-tested round-number-barrier screen (v19.25/v22.24, MARGINAL
weakening to NULL on generalization) as an independent, freshly-built
FX test -- no assumption that result transfers.

**Level definition, an engineering judgment, disclosed explicitly**:
round levels are multiples of 0.0050 (a common FX "round number"
convention combining full big-figures, e.g. 1.1000, and half-figures,
e.g. 1.1050) -- chosen for a reasonable event frequency, not tuned
against any result (frozen before any real-data run).

No session/date-boundary arithmetic is used in this construction at all
(a pure fixed-price-grid crossing on the continuous 1-minute series) --
the specific lookahead-bug class this project has repeatedly caught
(FX_H1/H10/H11/H12) does not apply here structurally, so no new
synthetic boundary test is needed; the crossing-detection logic itself
is nonetheless simple and directly inspectable (a single first-per-level
close-crossing condition, no forward-scan-to-confirm step, so the
sibling MNQ program's own separate "forward-scan-confirmation" lookahead
class also does not apply).

Mechanism, both tested equally (Sec 45, name the loser): CONTINUATION
(the round level carries no genuine informational content; a close
beyond it reflects real, still-unfolding order flow that keeps going)
vs. REJECTION (round levels attract resting orders -- stops and limits
clustered by market participants who think in round numbers -- so a
level test tends to reverse once that resting liquidity absorbs the
approach) -- direction not assumed in advance.

Primary output: P(the forward return at 15/30/60 minutes continues the
crossing's own direction) tested against a null of 0.5 via block
-bootstrap on the centered binary match indicator.

Discovery-phase screen (RESEARCH_RULES.md Sec 58) -- NOT a formal pre-registered
hypothesis, no variant budget consumed. Development 2019-2022,
validation 2023-2025, on both EUR/USD and GBP/USD independently.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
import pandas as pd

from engine.corpus import load_range
from engine.features.significance import block_bootstrap_mean

DEV_START, DEV_END = "2019-01-01", "2022-12-31"
VAL_START, VAL_END = "2023-01-01", "2025-12-31"
BLOCK_SIZE = 60  # ~1hr of 1-min bars, dependence horizon >= the longest forward window tested
ROUND_GRID = 0.0050
FORWARD_MINUTES = [15, 30, 60]


def find_crossings(m1: pd.DataFrame) -> pd.DataFrame:
    close = m1["close"]
    prior_close = close.shift(1)
    level_now = np.floor(close / ROUND_GRID) * ROUND_GRID
    level_prior = np.floor(prior_close / ROUND_GRID) * ROUND_GRID
    up_cross = level_now > level_prior
    down_cross = level_now < level_prior
    direction = pd.Series(0, index=m1.index)
    direction[up_cross] = 1
    direction[down_cross] = -1

    events = m1[direction != 0].copy()
    events["direction"] = direction[direction != 0]

    closes_arr = close.to_numpy()
    event_pos = m1.index.get_indexer(events.index)  # vectorized position lookup, no per-row dict scan
    for n in FORWARD_MINUTES:
        fwd_pos = event_pos + n
        valid = fwd_pos < len(closes_arr)
        fwd = np.full(len(events), np.nan)
        fwd[valid] = np.log(closes_arr[fwd_pos[valid]] / closes_arr[event_pos[valid]])
        events[f"fwd_{n}m"] = fwd
    return events.dropna(subset=[f"fwd_{n}m" for n in FORWARD_MINUTES])


def run_block(events: pd.DataFrame, start: str, end: str, label: str):
    print(f"\n{'=' * 90}\n{label}\n{'=' * 90}")
    block = events[(events.index >= pd.Timestamp(start, tz="UTC")) & (events.index <= pd.Timestamp(end, tz="UTC"))]
    print(f"  n events: {len(block):,}")
    if len(block) < 200:
        print("  too few obs, skipping")
        return
    for n in FORWARD_MINUTES:
        fwd_signed = block[f"fwd_{n}m"] * block["direction"]
        match = (fwd_signed > 0).astype(int)
        centered_match = (match - 0.5).tolist()
        res = block_bootstrap_mean(centered_match, block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
        p_cont = res.point_estimate + 0.5
        ret_res = block_bootstrap_mean(fwd_signed.tolist(), block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
        sig = "SIGNIFICANT" if res.p_value < 0.05 else "not significant"
        print(f"  {n}m: P(continuation)={p_cont:.3f}, p(vs 0.5)={res.p_value:.4f} [{sig}], "
              f"mean signed return={ret_res.point_estimate:+.6f} (p={ret_res.p_value:.4f})")


def main(symbol: str):
    print(f"Loading {symbol} 1-minute corpus (2019-2025)...")
    m1 = load_range(symbol, "2019-01-01", "2025-12-31")
    m1 = m1[m1["volume"] > 0]

    events = find_crossings(m1)
    print(f"Total round-number ({ROUND_GRID}) crossing events: {len(events):,}")

    run_block(events, DEV_START, DEV_END, f"DEVELOPMENT block ({DEV_START}..{DEV_END}) -- {symbol}")
    run_block(events, VAL_START, VAL_END, f"VALIDATION block ({VAL_START}..{VAL_END}) -- {symbol}")

    print(f"\n{'=' * 90}\nDiscovery-phase conclusion (not a formal hypothesis; no variant budget consumed)")
    print("=" * 90)


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--symbol", default="EURUSD")
    args = p.parse_args()
    main(args.symbol)
