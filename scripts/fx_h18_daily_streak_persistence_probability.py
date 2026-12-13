"""FX_H18 -- EUR/USD and GBP/USD daily streak persistence: does a run of
3+ consecutive same-direction daily closes predict CONTINUATION or
REVERSAL on the immediately following day?

Genuinely fresh construction, distinct from every prior FX_H1-H17 screen
-- FX_H9 tested only a single-day LAG-1 relationship (NULL, both pairs);
this asks whether requiring a genuine multi-day STREAK (not just
yesterday's own direction) sharpens or reverses that already-null
finding. Mirrors the sibling MNQ program's own daily-streak-continuation
screen (v22.137, NULL -- no momentum signal found, MNQ's own directional
constructions lean mean-reverting whenever they lean anywhere at all) as
an independent, freshly-built FX test -- no assumption that result
transfers.

Reuses the same UTC-calendar-day, thin-day-filtered daily construction
already established across FX_H9/H12/H14/H15/H17 -- no new date/session
-boundary arithmetic, so no new synthetic boundary test is required.

Mechanism, both tested equally (Sec 45, name the loser): CONTINUATION
(a genuine multi-day directional shift -- e.g. sustained carry/macro flow
-- becomes more credible, not less, the longer it persists) vs. REVERSAL
(a 3+-day run overextends short-term participants' own positioning,
priming a reversal once the streak's own momentum exhausts) -- direction
not assumed in advance.

Primary output: P(the day immediately following a 3+-day streak
continues the streak's own direction) tested against a null of 0.5 via
block-bootstrap on the centered binary match indicator. Mean signed
return reported alongside as effect-size context, not the primary test.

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

DEV_START, DEV_END = "2019-01-01", "2022-12-31"
VAL_START, VAL_END = "2023-01-01", "2025-12-31"
BLOCK_SIZE = 5
MIN_STREAK = 3


def build_daily(m1: pd.DataFrame) -> pd.DataFrame:
    m1 = m1[m1["volume"] > 0].copy()
    m1["utc_date"] = m1.index.date
    grp = m1.groupby("utc_date")
    daily = grp.agg(day_open=("open", "first"), day_close=("close", "last"), n=("close", "size"))
    daily = daily[daily["n"] >= 200]
    daily.index = pd.to_datetime(list(daily.index))
    daily = daily.sort_index()

    daily["day_ret"] = np.log(daily["day_close"] / daily["day_open"])
    daily = daily[daily["day_ret"] != 0]
    daily["sign"] = np.sign(daily["day_ret"])

    # causal running streak count: consecutive identical signs ending at (and including) yesterday,
    # fully known before today's own bar forms -- fires only once a streak of MIN_STREAK is confirmed
    signs = daily["sign"].to_numpy()
    n = len(signs)
    streak_len = np.zeros(n, dtype=int)
    for i in range(n):
        if i == 0:
            streak_len[i] = 1
        elif signs[i] == signs[i - 1]:
            streak_len[i] = streak_len[i - 1] + 1
        else:
            streak_len[i] = 1
    daily["streak_len_today"] = streak_len
    # yesterday's own streak (length + direction), fully known before today's bar closes
    daily["prior_streak_len"] = pd.Series(streak_len, index=daily.index).shift(1)
    daily["prior_streak_dir"] = daily["sign"].shift(1)
    daily["match"] = (daily["sign"] == daily["prior_streak_dir"]).astype(int)

    events = daily[daily["prior_streak_len"] >= MIN_STREAK].dropna(subset=["prior_streak_dir"])
    return events


def run_block(events: pd.DataFrame, start: str, end: str, label: str):
    print(f"\n{'=' * 90}\n{label}\n{'=' * 90}")
    block = events[(events.index >= pd.Timestamp(start)) & (events.index <= pd.Timestamp(end))]
    print(f"  n streak-events (>= {MIN_STREAK}-day streaks): {len(block):,}")
    if len(block) < 15:
        print("  too few obs, skipping")
        return

    centered_match = (block["match"] - 0.5).tolist()
    res = block_bootstrap_mean(centered_match, block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
    p_continuation = res.point_estimate + 0.5
    ci_low, ci_high = res.ci_low + 0.5, res.ci_high + 0.5
    signed_ret = (block["day_ret"] * block["prior_streak_dir"]).tolist()
    ret_res = block_bootstrap_mean(signed_ret, block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
    sig = "SIGNIFICANT" if res.p_value < 0.05 else "not significant"
    print(f"  P(continues streak direction)={p_continuation:.3f} "
          f"[CI {ci_low:.3f},{ci_high:.3f}], p(vs 0.5)={res.p_value:.4f} [{sig}]")
    print(f"  mean signed return={ret_res.point_estimate:+.6f}, p={ret_res.p_value:.4f}")


def run_year_check(events: pd.DataFrame, years: list[int]):
    print(f"\n{'=' * 90}\nYear-by-year: P(streak continuation)\n{'=' * 90}")
    for year in years:
        sub = events[(events.index >= pd.Timestamp(f"{year}-01-01")) & (events.index <= pd.Timestamp(f"{year}-12-31"))]
        if len(sub) < 20:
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

    events = build_daily(m1)
    print(f"Total >= {MIN_STREAK}-day-streak events: {len(events):,}")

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
