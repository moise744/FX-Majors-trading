"""FX_H10 -- does the London session's own net direction predict the
immediately-following New York session's own direction, same UTC
calendar date, on EUR/USD and GBP/USD independently?

Genuinely fresh session-transition construction, distinct from every
prior FX_H1-H9 screen (FX_H1 tested a LEVEL BREAK of the Asian range at
London open, not a plain directional alignment; FX_H2/H3 are intraday
extreme-move constructions with no session-transition logic at all;
FX_H9 is daily-resolution, no session split). Mirrors the sibling
XAU/USD program's own already-tested London->NY direction-alignment
screen (v22.393, NULL) as an independent, freshly-built FX test -- no
assumption that instrument transfers.

**Causal-safety check run FIRST, per this project's own hard-won FX_H1
lesson (two separate session-boundary lookahead bugs, both caught only
by a direct synthetic/timestamp check, not by reasoning alone)**:
`session_label()`'s own "NY wins the London/NY overlap" convention
assigns London local 08:00-16:00 and NY local 08:00-16:00 (America/
New_York) independently by local wall-clock hour -- unlike Tokyo (whose
own 00:00-08:00 JST window straddles the UTC date boundary and produces
a same-UTC-date residual fragment that occurs AFTER London/NY, the exact
defect that made the sibling XAU/USD program's own Asian-range/London
-breakout construction an ARTIFACT), London and NY's own local-hour
windows do not straddle midnight UTC on non-overlapping days and should
remain in genuine chronological order on the same UTC calendar date --
but this is verified directly below via a timestamp-ordering check
before any result is trusted, not merely assumed by analogy.

Mechanism, both tested equally (Sec 45, name the loser): CONTINUATION
(genuine directional pressure established during London's own deep
-liquidity session carries into NY) vs. EXHAUSTION/REVERSAL (London's
own move is largely priced in by the time NY's own US-domestic-driven
liquidity arrives, and NY corrects it) -- direction not assumed.

Primary output: P(NY direction matches London direction) tested against
a null of 0.5 via block-bootstrap on the centered binary match indicator
(this project's own `block_bootstrap_mean` tests against zero only --
shift the match series by -0.5 first, mathematically identical to
testing the raw hit-rate against 0.5).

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
from engine.features.sessions import session_label

DEV_START, DEV_END = "2019-01-01", "2022-12-31"
VAL_START, VAL_END = "2023-01-01", "2025-12-31"
BLOCK_SIZE = 5


def verify_causal_ordering(m1: pd.DataFrame) -> None:
    """Direct timestamp-ordering check: for every UTC date, London's own
    last bar must precede New York's own first bar. Per this project's
    own standing FX_H1 lesson -- verify, never merely assume."""
    labels = session_label(m1.index)
    utc_date = m1.index.date
    london_ts = pd.Series(m1.index, index=m1.index)[labels == "london"]
    ny_ts = pd.Series(m1.index, index=m1.index)[labels == "new_york"]

    london_last = london_ts.groupby(london_ts.index.date).max()
    ny_first = ny_ts.groupby(ny_ts.index.date).min()
    merged = pd.DataFrame({"london_last": london_last, "ny_first": ny_first}).dropna()
    violations = (merged["london_last"] >= merged["ny_first"]).sum()
    print(f"  Causal-ordering check: {len(merged):,} dates checked, {violations} violations "
          f"(london's own last bar AFTER ny's own first bar) -- {'PASS' if violations == 0 else 'FAIL'}")
    if violations > 0:
        raise RuntimeError("Causal-ordering check FAILED -- construction is not safe, aborting")


def build_daily(m1: pd.DataFrame) -> pd.DataFrame:
    m1 = m1.copy()
    m1["session"] = session_label(m1.index)
    m1["utc_date"] = m1.index.date

    london = m1[m1["session"] == "london"]
    ny = m1[m1["session"] == "new_york"]

    london_daily = london.groupby("utc_date").agg(london_open=("open", "first"), london_close=("close", "last"), n1=("close", "size"))
    ny_daily = ny.groupby("utc_date").agg(ny_open=("open", "first"), ny_close=("close", "last"), n2=("close", "size"))

    daily = london_daily.join(ny_daily, how="inner")
    daily = daily[(daily["n1"] >= 200) & (daily["n2"] >= 200)]
    daily.index = pd.to_datetime(list(daily.index))
    daily = daily.sort_index()

    daily["london_ret"] = np.log(daily["london_close"] / daily["london_open"])
    daily["ny_ret"] = np.log(daily["ny_close"] / daily["ny_open"])
    daily = daily[(daily["london_ret"] != 0) & (daily["ny_ret"] != 0)]
    daily["match"] = (np.sign(daily["ny_ret"]) == np.sign(daily["london_ret"])).astype(int)
    return daily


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
    signed_ret = (block["ny_ret"] * np.sign(block["london_ret"])).tolist()
    ret_res = block_bootstrap_mean(signed_ret, block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
    sig = "SIGNIFICANT" if res.p_value < 0.05 else "not significant"
    print(f"  P(NY continues London direction)={p_continuation:.3f} "
          f"[CI {ci_low:.3f},{ci_high:.3f}], p(vs 0.5)={res.p_value:.4f} [{sig}]")
    print(f"  mean signed NY return={ret_res.point_estimate:+.6f}, p={ret_res.p_value:.4f}")


def run_year_check(daily: pd.DataFrame, years: list[int]):
    print(f"\n{'=' * 90}\nYear-by-year: P(London/NY direction continuation)\n{'=' * 90}")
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

    print("Verifying causal ordering of London -> NY on the same UTC date...")
    verify_causal_ordering(m1)

    print("Building daily panel with London/NY direction alignment...")
    daily = build_daily(m1)
    print(f"Total usable trading days: {len(daily):,}")

    run_block(daily, DEV_START, DEV_END, f"DEVELOPMENT block ({DEV_START}..{DEV_END}) -- {symbol}")
    run_block(daily, VAL_START, VAL_END, f"VALIDATION block ({VAL_START}..{VAL_END}) -- {symbol}")
    run_year_check(daily, [2019, 2020, 2021, 2022, 2023, 2024, 2025])

    print(f"\n{'=' * 90}\nDiscovery-phase conclusion (not a formal hypothesis; no variant budget consumed)")
    print("=" * 90)


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--symbol", default="EURUSD")
    args = p.parse_args()
    main(args.symbol)
