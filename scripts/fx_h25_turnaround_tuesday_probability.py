"""FX_H25 -- EUR/USD and GBP/USD "Turnaround Tuesday": does Monday's own
full-session return predict Tuesday's own return (a CONDITIONAL,
cross-day interaction), genuinely distinct from the already-tested
UNCONDITIONAL day-of-week screen (FX_H11, MARGINAL for EUR/USD Thursday
specifically, NULL otherwise -- that screen tested each weekday's own
unconditional mean return, never a cross-day relationship between two
specific consecutive weekdays).

Mirrors the sibling MNQ program's own already-tested Turnaround Tuesday
screen (v22.65, NULL -- consistent with the staleness gate for a widely
-known discretionary pattern name) as an independent, freshly-built FX
test -- no assumption that result transfers.

Reuses the established UTC-calendar-day daily construction (already used
across FX_H9/H12/H14/H15/H17/H18/H19/H20/H21/H22/H24) -- weekday names
read directly from the same UTC-date index already used for aggregation
(`daily.index.day_name()`), NOT via any local-timezone conversion --
applying FX_H11's own hard-won lesson proactively (a UTC-vs-NY-local
day-of-week mismatch was caught and fixed there). No new date/session
-boundary arithmetic beyond this already-corrected pattern, so no new
synthetic boundary test is required.

Mechanism, both tested equally (Sec 45, name the loser): REVERSAL
(Monday's own move overextends on thin, gap-adjacent trading right after
the weekend's own closure, and Tuesday's own higher-participation
session corrects it) vs. CONTINUATION (Monday's own move reflects a
genuine, still-unfolding shift that Tuesday continues to price in) --
direction not assumed in advance.

Primary output: P(the immediately-following genuine Tuesday's own return
matches Monday's own direction) tested against a null of 0.5 via block
-bootstrap on the centered binary match indicator (Monday-holiday weeks,
where Tuesday is not genuinely the second trading day of the week,
skipped). Mean signed return reported alongside as effect-size context.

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
    daily["weekday"] = daily.index.day_name()
    daily["day_ret"] = np.log(daily["close"] / daily["open"])
    daily = daily[daily["day_ret"] != 0]

    idx = daily.index.to_numpy()
    weekdays = daily["weekday"].to_numpy()
    day_ret = daily["day_ret"].to_numpy()
    n = len(daily)

    rows = []
    for i in range(n - 1):
        if weekdays[i] != "Monday":
            continue
        j = i + 1
        if weekdays[j] != "Tuesday":
            continue  # the immediately-following trading day wasn't a genuine Tuesday -- skip
        rows.append({
            "tuesday_date": idx[j],
            "monday_ret": day_ret[i],
            "tuesday_ret": day_ret[j],
            "monday_dir": np.sign(day_ret[i]),
        })

    events = pd.DataFrame(rows).set_index("tuesday_date")
    events.index = pd.to_datetime(events.index)
    events["match"] = (np.sign(events["tuesday_ret"]) == events["monday_dir"]).astype(int)
    return events[events["monday_dir"] != 0]


def run_block(events: pd.DataFrame, start: str, end: str, label: str):
    print(f"\n{'=' * 90}\n{label}\n{'=' * 90}")
    block = events[(events.index >= pd.Timestamp(start)) & (events.index <= pd.Timestamp(end))]
    print(f"  n Monday->Tuesday pairs: {len(block):,}")
    if len(block) < 15:
        print("  too few obs, skipping")
        return

    centered_match = (block["match"] - 0.5).tolist()
    res = block_bootstrap_mean(centered_match, block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
    p_continuation = res.point_estimate + 0.5
    ci_low, ci_high = res.ci_low + 0.5, res.ci_high + 0.5
    signed_ret = (block["tuesday_ret"] * block["monday_dir"]).tolist()
    ret_res = block_bootstrap_mean(signed_ret, block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
    sig = "SIGNIFICANT" if res.p_value < 0.05 else "not significant"
    print(f"  P(Tuesday continues Monday's own direction)={p_continuation:.3f} "
          f"[CI {ci_low:.3f},{ci_high:.3f}], p(vs 0.5)={res.p_value:.4f} [{sig}]")
    print(f"  mean signed Tuesday return={ret_res.point_estimate:+.6f}, p={ret_res.p_value:.4f}")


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
    print(f"Total Monday->Tuesday pairs: {len(events):,}")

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
