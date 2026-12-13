"""FX_H14 -- EUR/USD and GBP/USD multi-day extreme-move reversal at
daily resolution.

Genuinely fresh mechanism, distinct from every prior FX_H1-H13 screen --
FX_H9-H12 use daily bars for a single-day lag or a weekly level; none
test a multi-day CUMULATIVE extreme move. Deliberately chosen per this
session's own explicit "favor larger natural per-event magnitude"
guidance (FX_H13's own lesson: a decisively significant gross edge on
1-minute-resolution round numbers still failed real cost by 5-15x --
this construction's own natural point/pip magnitude is a full order of
magnitude larger, being built on 3-day cumulative moves). Mirrors the
sibling MNQ program's own already-tested multi-day extreme-move
-reversal screen (v22.128, MARGINAL, its own largest-gross-magnitude
finding of that entire program) as an independent, freshly-built FX
test -- no assumption that result transfers.

Reuses FX_H12's own daily-OHLC construction verbatim (UTC-calendar-day,
thin-day filter) -- no new date/session-boundary arithmetic introduced,
so no new synthetic boundary test is required for this specific screen.

Mechanism, both tested equally (Sec 45, name the loser): REVERSAL
(capitulation/euphoria overshoot -- a large 3-day cumulative move
reflects urgent, forced flow that overshoots genuine fair value and
partially unwinds) vs. CONTINUATION (a genuine, still-unfolding
multi-day repricing, e.g. a real shift in relative rate expectations,
that persists) -- direction not assumed in advance.

Primary output: P(the forward 3/5-trading-day return continues the
extreme move's own direction) tested against a null of 0.5 via block
-bootstrap on the centered binary match indicator.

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
CUM_WINDOW = 3
ZSCORE_WINDOW = 60
EXTREME_DECILE = 0.10
FORWARD_DAYS = [3, 5]


def build_events(daily: pd.DataFrame) -> pd.DataFrame:
    daily = daily.copy()
    daily["log_close"] = np.log(daily["close"])
    daily["cum_ret"] = daily["log_close"].diff(CUM_WINDOW)
    # causal z-score: trailing window shifted by CUM_WINDOW so it never includes the still
    # -forming cum_ret's own most recent daily observations
    rolling_std = daily["cum_ret"].shift(1).rolling(ZSCORE_WINDOW).std()
    daily["cum_z"] = daily["cum_ret"] / rolling_std
    daily = daily.dropna(subset=["cum_z"])

    hi_thresh = daily["cum_z"].quantile(1 - EXTREME_DECILE)
    lo_thresh = daily["cum_z"].quantile(EXTREME_DECILE)
    events = daily[(daily["cum_z"] >= hi_thresh) | (daily["cum_z"] <= lo_thresh)].copy()
    events["direction"] = np.sign(events["cum_z"])

    closes = daily["close"].to_numpy()
    daily_pos = pd.Series(np.arange(len(daily)), index=daily.index)
    event_pos = daily_pos.reindex(events.index).to_numpy()
    for n in FORWARD_DAYS:
        fwd_pos = event_pos + n
        valid = fwd_pos < len(closes)
        fwd = np.full(len(events), np.nan)
        fwd[valid] = np.log(closes[fwd_pos[valid]] / closes[event_pos[valid]])
        events[f"fwd_{n}d"] = fwd
    return events.dropna(subset=[f"fwd_{n}d" for n in FORWARD_DAYS])


def run_block(events: pd.DataFrame, start: str, end: str, label: str):
    print(f"\n{'=' * 90}\n{label}\n{'=' * 90}")
    block = events[(events.index >= pd.Timestamp(start)) & (events.index <= pd.Timestamp(end))]
    print(f"  n events: {len(block):,}")
    if len(block) < 15:
        print("  too few obs, skipping")
        return
    for n in FORWARD_DAYS:
        fwd_signed = block[f"fwd_{n}d"] * block["direction"]
        match = (fwd_signed > 0).astype(int)
        centered_match = (match - 0.5).tolist()
        res = block_bootstrap_mean(centered_match, block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
        p_cont = res.point_estimate + 0.5
        ret_res = block_bootstrap_mean(fwd_signed.tolist(), block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
        sig = "SIGNIFICANT" if res.p_value < 0.05 else "not significant"
        print(f"  {n}d: P(continuation)={p_cont:.3f}, p(vs 0.5)={res.p_value:.4f} [{sig}], "
              f"mean signed return={ret_res.point_estimate:+.6f} (p={ret_res.p_value:.4f})")


def main(symbol: str):
    print(f"Loading {symbol} 1-minute corpus (2019-2025)...")
    m1 = load_range(symbol, "2019-01-01", "2025-12-31")
    daily = build_daily_ohlc(m1)
    events = build_events(daily)
    print(f"Total extreme-move events: {len(events):,}")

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
