"""FX_H21 -- EUR/USD and GBP/USD daily "Inside Day" (a day whose own
range is fully contained within the immediately preceding day's own
range) breakout: does the first subsequent close beyond the inside day's
own high/low predict CONTINUATION or REVERSAL over the following 1/3/5
trading days?

Genuinely fresh mechanism, distinct from every prior FX_H1-H20 screen --
FX_H4 tested a plain prior-day high/low breakout at INTRADAY resolution
(any ordinary day's own level, forward minutes); FX_H12 tested a prior
CALENDAR-WEEK's own level (a materially longer reference window); FX_H20
tested the mirror-opposite geometric configuration (an OUTSIDE day, no
compression precondition at all). This is the first screen requiring a
genuinely COMPRESSED reference day (an inside day specifically) before
its own subsequent breakout is evaluated, and the first at full DAILY
(not intraday) forward-return resolution. Mirrors the sibling MNQ
program's own already-tested Inside Day breakout screen (v22.268, NULL
-- a genuine sign flip between blocks) as an independent, freshly-built
FX test -- no assumption that result transfers.

**Causal-measurement discipline applied proactively** (learned directly
from the sibling MNQ program's own confirmed forward-scan-confirmation
lookahead lesson, v22.260/`feedback_forward_scan_confirmation_causality`):
the forward-return window is measured starting from the BREAKOUT day's
own close (the earliest point the breakout's own direction is genuinely,
causally known), never from the inside day itself -- an inside day alone
carries no directional information until a breakout genuinely occurs,
so measuring "forward from the inside day" would silently look ahead
into the very breakout this construction is trying to predict.

Reuses FX_H12's own `build_daily_ohlc()` verbatim (UTC-calendar-day,
proper OHLC) -- no new date/session-boundary arithmetic beyond a plain
forward array-position scan, so no new synthetic boundary test is
required for the daily-aggregation step itself; the forward-scan logic
is directly inspectable (a simple, bounded loop, no ambiguous label
joins).

Mechanism, both tested equally (Sec 45, name the loser): CONTINUATION
(Crabel-family resolution-of-compression account -- a tightening range
builds latent pressure that resolves and continues once broken) vs.
REVERSAL (the breakout is itself a false start on thin post-compression
liquidity, quickly fading once genuine two-sided flow reasserts) --
direction not assumed in advance.

Primary output: P(the forward 1/3/5-trading-day return continues the
breakout's own direction) tested against a null of 0.5 via block
-bootstrap on the centered binary match indicator. Mean signed return
reported alongside as effect-size context, not the primary test.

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
MAX_SCAN_DAYS = 15  # give up looking for a breakout after this many trading days
FORWARD_DAYS = [1, 3, 5]


def find_breakouts(daily: pd.DataFrame) -> pd.DataFrame:
    daily = daily.copy()
    daily["is_inside"] = (daily["high"] < daily["high"].shift(1)) & (daily["low"] > daily["low"].shift(1))
    highs = daily["high"].to_numpy()
    lows = daily["low"].to_numpy()
    closes = daily["close"].to_numpy()
    dates = daily.index.to_numpy()
    n = len(daily)
    inside_flags = daily["is_inside"].to_numpy()

    rows = []
    for i in range(1, n):
        if not inside_flags[i]:
            continue
        inside_high, inside_low = highs[i], lows[i]
        # scan forward from the day immediately after the inside day for the first breakout close
        breakout_pos = None
        direction = 0
        for j in range(i + 1, min(i + 1 + MAX_SCAN_DAYS, n)):
            if closes[j] > inside_high:
                breakout_pos, direction = j, 1
                break
            if closes[j] < inside_low:
                breakout_pos, direction = j, -1
                break
        if breakout_pos is None:
            continue
        rec = {"inside_date": dates[i], "breakout_date": dates[breakout_pos], "direction": direction}
        for h in FORWARD_DAYS:
            fwd_pos = breakout_pos + h
            if fwd_pos >= n:
                rec[f"fwd_{h}d"] = np.nan
                continue
            # forward return measured FROM the breakout day's own close -- the confirmation bar,
            # never the inside day itself, per the causal-measurement discipline stated above
            rec[f"fwd_{h}d"] = np.log(closes[fwd_pos] / closes[breakout_pos])
        rows.append(rec)

    events = pd.DataFrame(rows).set_index("breakout_date")
    events.index = pd.to_datetime(events.index)
    return events.dropna(subset=[f"fwd_{h}d" for h in FORWARD_DAYS])


def run_block(events: pd.DataFrame, start: str, end: str, label: str):
    print(f"\n{'=' * 90}\n{label}\n{'=' * 90}")
    block = events[(events.index >= pd.Timestamp(start)) & (events.index <= pd.Timestamp(end))]
    print(f"  n inside-day-breakout events: {len(block):,}")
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
    events = find_breakouts(daily)
    print(f"Total inside-day-breakout events: {len(events):,}")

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
