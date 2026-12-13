"""FX_H19 -- EUR/USD vs. GBP/USD daily relative-performance divergence:
after an extreme same-day divergence between the two pairs' own daily
returns, does the divergence PERSIST (the leader keeps leading) or
CONVERGE (the laggard catches up, or the leader gives back its own
relative gain) on the immediately following day?

Genuinely fresh mechanism, the first CROSS-PAIR construction in this
program's own record -- every prior FX_H1-H18 screen tested a single
pair in isolation. EUR/USD and GBP/USD share a large common USD-driven
factor (both are USD-quote pairs, both react to the same US macro/rate
news), so a day where one pair moves materially more than the other in
its own local-currency terms is a genuine, objectively measurable
relative-strength event, independent of either pair's own absolute
direction that day.

Reuses the established UTC-calendar-day, thin-day-filtered daily
construction (already used across FX_H9/H12/H14/H15/H17/H18) for BOTH
pairs independently before aligning them by date -- no new date/session
-boundary arithmetic of the class already caught in this project (no
tokyo/london session-label combination, no cross-midnight logic), so no
new synthetic boundary test is required.

**Deliberately avoids a look-ahead-adjacent regression-to-the-mean
artifact already documented and corrected in the sibling MNQ program**
(v22.220, `feedback`-worthy lesson: predicting the CHANGE in an already
-selected extreme spread from its own baseline is close to tautological,
since a random walk started at an extreme regresses toward its own mean
by construction even with zero real dynamics). This screen sidesteps
that trap entirely by never differencing the forward spread from the
triggering day's own baseline value -- it only asks whether the
FOLLOWING day's own fresh spread sign matches the triggering day's own
sign, exactly the same "P(continuation)" framing already used at FX_H9.

Mechanism, both tested equally (Sec 45, name the loser): CONTINUATION
(the day's own relative outperformance reflects genuine, pair-specific
information -- e.g. UK-specific vs. Eurozone-specific news -- that
persists into the next session) vs. CONVERGENCE (both pairs share a
large common USD factor; a one-day relative divergence is largely noise
around that shared factor, and convergence/basket arbitrage trading
between two closely related majors pulls the spread back) -- direction
not assumed in advance.

Primary output: P(the following day's own EUR/USD-minus-GBP/USD return
spread has the SAME sign as the triggering day's own extreme spread)
tested against a null of 0.5 via block-bootstrap on the centered binary
match indicator. Mean signed spread reported alongside as effect-size
context, not the primary test.

Discovery-phase screen (RESEARCH_RULES.md Sec 58) -- NOT a formal pre-registered
hypothesis, no variant budget consumed. Development 2019-2022,
validation 2023-2025.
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
ZSCORE_WINDOW = 20
EXTREME_TERCILE = 1 / 3  # top/bottom third of the |z-score| distribution


def build_daily_returns(symbol: str) -> pd.Series:
    m1 = load_range(symbol, "2019-01-01", "2025-12-31")
    m1 = m1[m1["volume"] > 0].copy()
    m1["utc_date"] = m1.index.date
    grp = m1.groupby("utc_date")
    daily = grp.agg(day_open=("open", "first"), day_close=("close", "last"), n=("close", "size"))
    daily = daily[daily["n"] >= 200]
    daily.index = pd.to_datetime(list(daily.index))
    daily = daily.sort_index()
    day_ret = np.log(daily["day_close"] / daily["day_open"])
    day_ret = day_ret[day_ret != 0]
    return day_ret


def build_spread(eur_ret: pd.Series, gbp_ret: pd.Series) -> pd.DataFrame:
    df = pd.DataFrame({"eur_ret": eur_ret, "gbp_ret": gbp_ret}).dropna()
    df["spread"] = df["eur_ret"] - df["gbp_ret"]  # positive = EUR/USD relatively outperforming GBP/USD that day
    # causal z-score: trailing window shifted by 1, so today's own spread never enters its own z-score
    roll_mean = df["spread"].shift(1).rolling(ZSCORE_WINDOW).mean()
    roll_std = df["spread"].shift(1).rolling(ZSCORE_WINDOW).std()
    df["spread_z"] = (df["spread"] - roll_mean) / roll_std
    df["fwd_spread"] = df["spread"].shift(-1)
    df["fwd_sign"] = np.sign(df["fwd_spread"])
    df["event_sign"] = np.sign(df["spread"])
    df["match"] = (df["fwd_sign"] == df["event_sign"]).astype(int)
    return df.dropna(subset=["spread_z", "fwd_spread"])


def run_block(df: pd.DataFrame, start: str, end: str, label: str):
    print(f"\n{'=' * 90}\n{label}\n{'=' * 90}")
    block = df[(df.index >= pd.Timestamp(start)) & (df.index <= pd.Timestamp(end))]
    if len(block) < 45:
        print("  too few obs, skipping")
        return
    hi = block["spread_z"].abs().quantile(1 - EXTREME_TERCILE)
    events = block[block["spread_z"].abs() >= hi]
    print(f"  n extreme-divergence events: {len(events):,} (of {len(block):,} days)")

    centered_match = (events["match"] - 0.5).tolist()
    res = block_bootstrap_mean(centered_match, block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
    p_persist = res.point_estimate + 0.5
    ci_low, ci_high = res.ci_low + 0.5, res.ci_high + 0.5
    signed_fwd = (events["fwd_spread"] * events["event_sign"]).tolist()
    ret_res = block_bootstrap_mean(signed_fwd, block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
    sig = "SIGNIFICANT" if res.p_value < 0.05 else "not significant"
    print(f"  P(divergence PERSISTS)={p_persist:.3f} [CI {ci_low:.3f},{ci_high:.3f}], "
          f"p(vs 0.5)={res.p_value:.4f} [{sig}]")
    print(f"  mean signed forward spread={ret_res.point_estimate:+.6f}, p={ret_res.p_value:.4f}")


def run_year_check(df: pd.DataFrame, years: list[int]):
    print(f"\n{'=' * 90}\nYear-by-year: P(divergence persists)\n{'=' * 90}")
    for year in years:
        yr = df[(df.index >= pd.Timestamp(f"{year}-01-01")) & (df.index <= pd.Timestamp(f"{year}-12-31"))]
        if len(yr) < 60:
            print(f"  {year}: too few obs, skipping")
            continue
        hi = yr["spread_z"].abs().quantile(1 - EXTREME_TERCILE)
        events = yr[yr["spread_z"].abs() >= hi]
        if len(events) < 15:
            print(f"  {year}: n={len(events)}, too few events, skipping")
            continue
        centered_match = (events["match"] - 0.5).tolist()
        res = block_bootstrap_mean(centered_match, block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
        p_persist = res.point_estimate + 0.5
        sig = "SIGNIFICANT" if res.p_value < 0.05 else "not significant"
        print(f"  {year}: n={len(events)}, P(persists)={p_persist:.3f}, p={res.p_value:.4f} [{sig}]")


def main():
    print("Loading EURUSD and GBPUSD 1-minute corpora (2019-2025)...")
    eur_ret = build_daily_returns("EURUSD")
    gbp_ret = build_daily_returns("GBPUSD")
    df = build_spread(eur_ret, gbp_ret)
    print(f"Total aligned trading days: {len(df):,}")

    run_block(df, DEV_START, DEV_END, f"DEVELOPMENT block ({DEV_START}..{DEV_END}) -- EURUSD-GBPUSD spread")
    run_block(df, VAL_START, VAL_END, f"VALIDATION block ({VAL_START}..{VAL_END}) -- EURUSD-GBPUSD spread")
    run_year_check(df, [2019, 2020, 2021, 2022, 2023, 2024, 2025])

    print(f"\n{'=' * 90}\nDiscovery-phase conclusion (not a formal hypothesis; no variant budget consumed)")
    print("=" * 90)


if __name__ == "__main__":
    main()
