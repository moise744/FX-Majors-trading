"""FX_H9 -- EUR/USD (and GBP/USD, tested independently) daily lag-1 return
continuation, per RESEARCH_RULES.md v1.2's own newly-widened scope (2026-09-12):
discovery may use ANY timeframe, including daily bars for higher
-timeframe analysis. This is the first screen in this program to use
daily (not intraday) resolution.

Genuinely fresh construction, distinct from every prior FX_H1-H8 screen
(all intraday: session-transition breakouts, extreme-move reversal,
prior-day-level acceptance/rejection, volatility compression/expansion,
NFP/CPI release reactions). Mirrors the sibling MNQ/XAU-USD program's
own already-tested "daily lag-1 return" construction (MNQ: MARGINAL,
decisive dev-block reversal, v22.364; XAU/USD spot gold: NULL, v22.394)
as an independent, freshly-built test on FX majors -- no assumption any
prior-instrument result transfers (RESEARCH_RULES.md Sec 93's own cross-pair
-independence discipline, applied here across instrument classes too).

Primary output, per the sibling program's own conditional-directional
-probability framing (a genuinely useful methodology this program adopts
by choice, not obligation, since it separates "does a real directional
skew exist" from "is the average return large" cleanly): P(today's daily
return matches yesterday's own direction), tested against a null of 0.5
via block-bootstrap on the CENTERED binary match indicator (this
project's own `block_bootstrap_mean` tests a series against zero only,
so the match series is shifted by -0.5 before testing -- mathematically
identical to testing the raw hit-rate against 0.5). Mean signed return
reported alongside as effect-size context, not the primary test.

Mechanism, both tested with equal seriousness (Sec 45, name the loser):
CONTINUATION (a genuine, still-unfolding daily directional shift, e.g.
a multi-session macro/carry flow) vs. REVERSAL (yesterday's own move
overextends intraday and mean-reverts by the next full day) -- direction
not assumed in advance.

Construction: daily bars built from the 1-minute corpus at UTC-day
resolution (00:00-23:59 UTC, the corpus's own native timestamp
convention -- no session-boundary arithmetic of any kind, sidestepping
FX_H1's own hard-won lesson about session/date-boundary lookahead bugs
entirely). yesterday_direction = sign of the prior UTC day's own
open-to-close return; target = sign of today's own UTC-day open-to-close
return. Weekend days with negligible volume are dropped via
`drop_flat_bars`-style filtering (nonzero volume required for both the
day's own open and close bar).

Discovery-phase screen (RESEARCH_RULES.md Sec 58) -- NOT a formal, pre
-registered hypothesis, no variant budget consumed (Sec 109: no per-pair
budget exists yet). Development 2019-2022, validation 2023-2025.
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


def build_daily(m1: pd.DataFrame) -> pd.DataFrame:
    m1 = m1[m1["volume"] > 0].copy()
    m1["utc_date"] = m1.index.date
    grp = m1.groupby("utc_date")
    daily = grp.agg(day_open=("open", "first"), day_close=("close", "last"), n=("close", "size"))
    daily = daily[daily["n"] >= 200]  # require a genuine full trading day, not a thin weekend edge
    daily.index = pd.to_datetime(list(daily.index))
    daily = daily.sort_index()

    daily["day_ret"] = np.log(daily["day_close"] / daily["day_open"])
    daily = daily[daily["day_ret"] != 0]
    daily["prior_direction"] = np.sign(daily["day_ret"]).shift(1)
    daily["match"] = (np.sign(daily["day_ret"]) == daily["prior_direction"]).astype(int)
    return daily.dropna(subset=["prior_direction"])


def run_block(daily: pd.DataFrame, start: str, end: str, label: str):
    print(f"\n{'=' * 90}\n{label}\n{'=' * 90}")
    block = daily[(daily.index >= pd.Timestamp(start)) & (daily.index <= pd.Timestamp(end))]
    print(f"  n days: {len(block):,}")
    if len(block) < 15:
        print("  too few obs, skipping")
        return

    centered_match = (block["match"] - 0.5).tolist()
    res = block_bootstrap_mean(centered_match, block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
    p_continuation = res.point_estimate + 0.5
    ci_low, ci_high = res.ci_low + 0.5, res.ci_high + 0.5
    signed_ret = (block["day_ret"] * block["prior_direction"]).tolist()
    ret_res = block_bootstrap_mean(signed_ret, block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
    sig = "SIGNIFICANT" if res.p_value < 0.05 else "not significant"
    print(f"  P(continues prior day's direction)={p_continuation:.3f} "
          f"[CI {ci_low:.3f},{ci_high:.3f}], p(vs 0.5)={res.p_value:.4f} [{sig}]")
    print(f"  mean signed return={ret_res.point_estimate:+.6f}, p={ret_res.p_value:.4f}")


def run_year_check(daily: pd.DataFrame, years: list[int]):
    print(f"\n{'=' * 90}\nYear-by-year: P(daily lag-1 continuation)\n{'=' * 90}")
    for year in years:
        sub = daily[(daily.index >= pd.Timestamp(f"{year}-01-01")) & (daily.index <= pd.Timestamp(f"{year}-12-31"))]
        if len(sub) < 30:
            print(f"  {year}: too few obs, skipping")
            continue
        centered_match = (sub["match"] - 0.5).tolist()
        res = block_bootstrap_mean(centered_match, block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
        p_continuation = res.point_estimate + 0.5
        sig = "SIGNIFICANT" if res.p_value < 0.05 else "not significant"
        print(f"  {year}: n={len(sub)}, P(continuation)={p_continuation:.3f}, p={res.p_value:.4f} [{sig}]")


def main(symbol: str):
    print(f"Loading {symbol} 1-minute corpus (2019-2025)...")
    m1 = load_range(symbol, "2019-01-01", "2025-12-31")

    print("Building daily panel with lag-1 direction...")
    daily = build_daily(m1)
    print(f"Total usable trading days: {len(daily):,}")

    run_block(daily, DEV_START, DEV_END, f"DEVELOPMENT block ({DEV_START}..{DEV_END}) -- {symbol}")
    run_block(daily, VAL_START, VAL_END, f"VALIDATION block ({VAL_START}..{VAL_END}) -- {symbol}")
    run_year_check(daily, [2019, 2020, 2021, 2022, 2023, 2024, 2025])

    print(f"\n{'=' * 90}\nDiscovery-phase conclusion (not a formal hypothesis; no variant budget consumed)")
    print("=" * 90)
    print("Primary output: conditional directional probability (P(continuation) vs. 50%), effect size,")
    print("year-by-year stability, and dev/validation OOS result.")


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--symbol", default="EURUSD")
    args = p.parse_args()
    main(args.symbol)
