"""FX_H20 -- EUR/USD and GBP/USD daily "Outside Day" (a day whose own
range fully contains the immediately preceding day's own range): does
the outside day's own net directional resolution (close vs. open)
predict CONTINUATION or REVERSAL on the immediately following day?

Genuinely fresh mechanism family (daily candle geometry), never tested
in this program before -- every prior FX_H1-H19 screen used either an
intraday construction, a level/breakout, a streak, or a cross-pair
relationship, none a single-bar range-geometry classification at daily
resolution. Mirrors the sibling MNQ program's own already-tested outside
-bar screen (v22.27, NULL at 1-minute resolution) as an independent,
freshly-built, DAILY-resolution FX test -- no assumption that result
transfers across either instrument or timeframe.

Reuses FX_H12's own `build_daily_ohlc()` verbatim (UTC-calendar-day,
thin-day filter, proper OHLC) -- no new date/session-boundary arithmetic
introduced, so no new synthetic boundary test is required.

Mechanism, both tested equally (Sec 45, name the loser): an outside day
(own high > prior high AND own low < prior low) reflects a decisive net
directional resolution after a full engulfing test of both sides --
classic technical-analysis teaching reads this as an exhaustion/
REVERSAL signal (the wide range wicks out both extremes before settling,
a climactic move); an equally plausible CONTINUATION account holds that
the wide range instead reflects genuine information/participation
strong enough to decisively break through both the prior day's own
boundaries, and that resolution persists.

Primary output: P(the following day's own return matches the outside
day's own direction) tested against a null of 0.5 via block-bootstrap on
the centered binary match indicator. Mean signed return reported
alongside as effect-size context, not the primary test.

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


def build_events(daily: pd.DataFrame) -> pd.DataFrame:
    daily = daily.copy()
    daily["is_outside"] = (daily["high"] > daily["high"].shift(1)) & (daily["low"] < daily["low"].shift(1))
    daily["day_ret"] = np.log(daily["close"] / daily["open"])
    daily = daily[daily["day_ret"] != 0]
    daily["direction"] = np.sign(daily["day_ret"])
    daily["fwd_ret"] = daily["day_ret"].shift(-1)
    daily["fwd_sign"] = np.sign(daily["fwd_ret"])
    daily["match"] = (daily["fwd_sign"] == daily["direction"]).astype(int)

    events = daily[daily["is_outside"]].dropna(subset=["fwd_ret"])
    return events


def run_block(events: pd.DataFrame, start: str, end: str, label: str):
    print(f"\n{'=' * 90}\n{label}\n{'=' * 90}")
    block = events[(events.index >= pd.Timestamp(start)) & (events.index <= pd.Timestamp(end))]
    print(f"  n outside-day events: {len(block):,}")
    if len(block) < 15:
        print("  too few obs, skipping")
        return

    centered_match = (block["match"] - 0.5).tolist()
    res = block_bootstrap_mean(centered_match, block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
    p_continuation = res.point_estimate + 0.5
    ci_low, ci_high = res.ci_low + 0.5, res.ci_high + 0.5
    signed_ret = (block["fwd_ret"] * block["direction"]).tolist()
    ret_res = block_bootstrap_mean(signed_ret, block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
    sig = "SIGNIFICANT" if res.p_value < 0.05 else "not significant"
    print(f"  P(continuation)={p_continuation:.3f} [CI {ci_low:.3f},{ci_high:.3f}], "
          f"p(vs 0.5)={res.p_value:.4f} [{sig}]")
    print(f"  mean signed forward return={ret_res.point_estimate:+.6f}, p={ret_res.p_value:.4f}")


def run_year_check(events: pd.DataFrame, years: list[int]):
    print(f"\n{'=' * 90}\nYear-by-year: P(continuation)\n{'=' * 90}")
    for year in years:
        sub = events[(events.index >= pd.Timestamp(f"{year}-01-01")) & (events.index <= pd.Timestamp(f"{year}-12-31"))]
        if len(sub) < 15:
            print(f"  {year}: n={len(sub)}, too few obs, skipping")
            continue
        centered_match = (sub["match"] - 0.5).tolist()
        res = block_bootstrap_mean(centered_match, block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
        p_continuation = res.point_estimate + 0.5
        sig = "SIGNIFICANT" if res.p_value < 0.05 else "not significant"
        print(f"  {year}: n={len(sub)}, P(continuation)={p_continuation:.3f}, p={res.p_value:.4f} [{sig}]")


def main(symbol: str):
    print(f"Loading {symbol} 1-minute corpus (2019-2025)...")
    m1 = load_range(symbol, "2019-01-01", "2025-12-31")
    daily = build_daily_ohlc(m1)
    events = build_events(daily)
    print(f"Total outside-day events: {len(events):,} (of {len(daily):,} days)")

    run_block(events, DEV_START, DEV_END, f"DEVELOPMENT block ({DEV_START}..{DEV_END}) -- {symbol}")
    run_block(events, VAL_START, VAL_END, f"VALIDATION block ({VAL_START}..{VAL_END}) -- {symbol}")
    run_year_check(events, [2019, 2020, 2021, 2022, 2023, 2024, 2025])

    print(f"\n{'=' * 90}\nDiscovery-phase conclusion (not a formal hypothesis; no variant budget consumed)")
    print("=" * 90)


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--symbol", default="EURUSD")
    args = p.parse_args()
    main(args.symbol)
