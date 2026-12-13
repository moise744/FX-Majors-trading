"""FX_H22 -- EUR/USD and GBP/USD daily rejection ("pin bar") candle: does
a day with a long rejection wick (own lower/upper-wick proportion of
total range >= 0.6, body proportion <= 0.3) predict CONTINUATION in the
wick's own extreme direction, or REVERSAL (the classic pin-bar reading)
on the following day?

Genuinely fresh mechanism family (single-bar wick/body geometry at daily
resolution), never tested in this program before -- FX_H20/H21 tested
range-CONTAINMENT geometry (outside/inside days), not wick/body ratios;
every other prior FX_H1-H21 screen used a level, streak, or cross-pair
construction, none a candle-shape classification. Mirrors the sibling
MNQ program's own already-tested rejection-candle screen (v19.3, NULL at
1-minute resolution) as an independent, freshly-built, DAILY-resolution
FX test -- no assumption that result transfers across either instrument
or timeframe.

Reuses FX_H12's own `build_daily_ohlc()` verbatim (UTC-calendar-day,
proper OHLC) -- no new date/session-boundary arithmetic introduced, so
no new synthetic boundary test is required.

Mechanism, both tested equally (Sec 45, name the loser): the classic
technical-analysis reading is REVERSAL (a long wick reflects an
aggressive intraday push that was decisively rejected -- e.g. a failed
attempt to extend a move, absorbed by opposing flow, implying the
rejection's own opposite direction is more likely next); an equally
plausible CONTINUATION account holds the wick instead reflects genuine,
still-unfolding pressure in the wick's own extreme direction that simply
had not yet resolved by the day's own close -- direction not assumed in
advance.

Primary output: P(the following day's own return matches the
REJECTION's own implied direction, i.e. opposite the wick's own extreme)
tested against a null of 0.5 via block-bootstrap on the centered binary
match indicator. Mean signed return reported alongside as effect-size
context, not the primary test.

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
WICK_RATIO_THRESHOLD = 0.6
BODY_RATIO_THRESHOLD = 0.3


def build_events(daily: pd.DataFrame) -> pd.DataFrame:
    daily = daily.copy()
    rng = daily["high"] - daily["low"]
    valid_range = rng > 0
    body = (daily["close"] - daily["open"]).abs()
    upper_wick = daily["high"] - daily[["open", "close"]].max(axis=1)
    lower_wick = daily[["open", "close"]].min(axis=1) - daily["low"]

    body_ratio = body / rng
    upper_wick_ratio = upper_wick / rng
    lower_wick_ratio = lower_wick / rng

    # bullish rejection: a long LOWER wick rejects the downside -- the rejection's own implied
    # direction is UP (reversal from the wick's own extreme, i.e. the low)
    bullish_rejection = valid_range & (lower_wick_ratio >= WICK_RATIO_THRESHOLD) & (body_ratio <= BODY_RATIO_THRESHOLD)
    # bearish rejection: a long UPPER wick rejects the upside -- implied direction is DOWN
    bearish_rejection = valid_range & (upper_wick_ratio >= WICK_RATIO_THRESHOLD) & (body_ratio <= BODY_RATIO_THRESHOLD)

    daily["direction"] = 0
    daily.loc[bullish_rejection, "direction"] = 1
    daily.loc[bearish_rejection, "direction"] = -1
    daily["fwd_ret"] = np.log(daily["close"].shift(-1) / daily["close"])
    daily["fwd_sign"] = np.sign(daily["fwd_ret"])
    daily["match"] = (daily["fwd_sign"] == daily["direction"]).astype(int)

    events = daily[daily["direction"] != 0].dropna(subset=["fwd_ret"])
    return events


def run_block(events: pd.DataFrame, start: str, end: str, label: str):
    print(f"\n{'=' * 90}\n{label}\n{'=' * 90}")
    block = events[(events.index >= pd.Timestamp(start)) & (events.index <= pd.Timestamp(end))]
    print(f"  n rejection-candle events: {len(block):,}")
    if len(block) < 15:
        print("  too few obs, skipping")
        return

    centered_match = (block["match"] - 0.5).tolist()
    res = block_bootstrap_mean(centered_match, block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
    p_reversal = res.point_estimate + 0.5
    ci_low, ci_high = res.ci_low + 0.5, res.ci_high + 0.5
    signed_ret = (block["fwd_ret"] * block["direction"]).tolist()
    ret_res = block_bootstrap_mean(signed_ret, block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
    sig = "SIGNIFICANT" if res.p_value < 0.05 else "not significant"
    print(f"  P(REVERSAL, matches rejection's own implied direction)={p_reversal:.3f} "
          f"[CI {ci_low:.3f},{ci_high:.3f}], p(vs 0.5)={res.p_value:.4f} [{sig}]")
    print(f"  mean signed forward return={ret_res.point_estimate:+.6f}, p={ret_res.p_value:.4f}")


def run_year_check(events: pd.DataFrame, years: list[int]):
    print(f"\n{'=' * 90}\nYear-by-year: P(reversal)\n{'=' * 90}")
    for year in years:
        sub = events[(events.index >= pd.Timestamp(f"{year}-01-01")) & (events.index <= pd.Timestamp(f"{year}-12-31"))]
        if len(sub) < 15:
            print(f"  {year}: n={len(sub)}, too few obs, skipping")
            continue
        centered_match = (sub["match"] - 0.5).tolist()
        res = block_bootstrap_mean(centered_match, block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
        p_reversal = res.point_estimate + 0.5
        sig = "SIGNIFICANT" if res.p_value < 0.05 else "not significant"
        print(f"  {year}: n={len(sub)}, P(reversal)={p_reversal:.3f}, p={res.p_value:.4f} [{sig}]")


def main(symbol: str):
    print(f"Loading {symbol} 1-minute corpus (2019-2025)...")
    m1 = load_range(symbol, "2019-01-01", "2025-12-31")
    daily = build_daily_ohlc(m1)
    events = build_events(daily)
    print(f"Total rejection-candle events: {len(events):,} (of {len(daily):,} days)")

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
