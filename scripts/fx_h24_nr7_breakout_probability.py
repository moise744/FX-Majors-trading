"""FX_H24 -- EUR/USD and GBP/USD "NR7" (Narrowest Range of 7 trading
days, Toby Crabel's own systematic-trading literature): does the first
close beyond an NR7 day's own high/low, on the immediately following
trading day, predict CONTINUATION or REVERSAL over the following 1/3/5
trading days?

Genuinely fresh compression definition, distinct from every prior
FX_H1-H23 screen -- FX_H5/H6 used a rolling z-score of range (a
continuous, distributional measure); FX_H21 used a containment
definition (an inside day, entirely inside the PRIOR day's own range).
NR7 is a genuinely different, classical construction: the narrowest of
the trailing 7 days, which does not require containment within any
single prior day and can itself be an expanding-range day relative to
two days ago. Mirrors the sibling MNQ program's own already-tested NR7
screen (v22.83, NULL) as an independent, freshly-built FX test -- no
assumption that result transfers.

Reuses FX_H12's own `build_daily_ohlc()` verbatim (UTC-calendar-day,
proper OHLC) -- no new date/session-boundary arithmetic introduced, so
no new synthetic boundary test is required.

**Causal-measurement discipline applied proactively** (per the lesson
already learned and applied at FX_H21): the breakout is restricted to
the SINGLE immediately-following trading day only (no multi-day forward
scan), and forward returns for the 1/3/5-day horizons are measured
starting from the BREAKOUT day's own close, never from the NR7 day
itself.

Mechanism, both tested equally (Sec 45, name the loser): Crabel's own
CONTINUATION account (an unusually narrow range reflects a coiled,
low-volatility state whose eventual resolution tends to run) vs.
REVERSAL (a narrow-range breakout is a false start on thin post
-compression liquidity, quickly faded) -- direction not assumed in
advance.

Primary output: P(the forward 1/3/5-trading-day return, from the
breakout day's own close, continues the breakout's own direction)
tested against a null of 0.5 via block-bootstrap on the centered binary
match indicator. Mean signed return reported alongside as effect-size
context.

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
from fx_h12_prior_week_level_breakout_probability import build_daily_ohlc

DEV_START, DEV_END = "2019-01-01", "2022-12-31"
VAL_START, VAL_END = "2023-01-01", "2025-12-31"
BLOCK_SIZE = 5
NR_WINDOW = 7
FORWARD_DAYS = [1, 3, 5]


def find_events(daily: pd.DataFrame) -> pd.DataFrame:
    daily = daily.copy()
    rng = daily["high"] - daily["low"]
    daily["is_nr7"] = rng <= rng.rolling(NR_WINDOW).min()  # today's own range is the min of the trailing 7 (incl. today)

    closes = daily["close"].to_numpy()
    highs = daily["high"].to_numpy()
    lows = daily["low"].to_numpy()
    n = len(daily)
    nr7_flags = daily["is_nr7"].to_numpy()

    rows = []
    for i in range(n - 1):
        if not nr7_flags[i]:
            continue
        j = i + 1  # the single immediately-following trading day only
        direction = 0
        if closes[j] > highs[i]:
            direction = 1
        elif closes[j] < lows[i]:
            direction = -1
        if direction == 0:
            continue
        rec = {"breakout_date": daily.index[j], "direction": direction}
        for h in FORWARD_DAYS:
            fwd_pos = j + h
            if fwd_pos >= n:
                rec[f"fwd_{h}d"] = np.nan
                continue
            # forward return measured FROM the breakout day's own close, never the NR7 day itself
            rec[f"fwd_{h}d"] = np.log(closes[fwd_pos] / closes[j])
        rows.append(rec)

    events = pd.DataFrame(rows).set_index("breakout_date")
    events.index = pd.to_datetime(events.index)
    return events.dropna(subset=[f"fwd_{h}d" for h in FORWARD_DAYS])


def run_block(events: pd.DataFrame, start: str, end: str, label: str):
    print(f"\n{'=' * 90}\n{label}\n{'=' * 90}")
    block = events[(events.index >= pd.Timestamp(start)) & (events.index <= pd.Timestamp(end))]
    print(f"  n NR7-breakout events: {len(block):,}")
    if len(block) < 15:
        print("  too few obs, skipping")
        return
    for h in FORWARD_DAYS:
        fwd_signed = block[f"fwd_{h}d"] * block["direction"]
        match = (fwd_signed > 0).astype(int)
        centered_match = (match - 0.5).tolist()
        res = block_bootstrap_mean(centered_match, block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
        p_continuation = res.point_estimate + 0.5
        ret_res = block_bootstrap_mean(fwd_signed.tolist(), block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
        sig = "SIGNIFICANT" if res.p_value < 0.05 else "not significant"
        print(f"  {h}d: P(continuation)={p_continuation:.3f}, p(vs 0.5)={res.p_value:.4f} [{sig}], "
              f"mean signed return={ret_res.point_estimate:+.6f} (p={ret_res.p_value:.4f})")


def main(symbol: str):
    print(f"Loading {symbol} 1-minute corpus (2019-2025)...")
    m1 = load_range(symbol, "2019-01-01", "2025-12-31")
    daily = build_daily_ohlc(m1)
    events = find_events(daily)
    print(f"Total NR7-breakout events: {len(events):,}")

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
