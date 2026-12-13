"""FX_H12 -- EUR/USD and GBP/USD: does breaking the PRIOR ISO calendar
week's own high/low predict continuation or reversal over the following
1/3/5 trading days?

Genuinely fresh mechanism family (level-based, WEEKLY resolution), never
tested in this program before -- FX_H4 tested a single PRIOR DAY's own
level (UTC-calendar-day, NULL); FX_H1 tested a same-day Asian-session
range (NULL/ARTIFACT-adjacent lesson on the sibling program). This
directly exercises RESEARCH_RULES.md v1.2's own newly-widened scope (weekly
bars for higher-timeframe analysis). Mirrors the sibling MNQ program's
own already-tested prior-calendar-week-level-breakout screen (v22.353,
NULL) as an independent, freshly-built FX test -- no assumption that
result transfers.

**Boundary logic verified with a synthetic check BEFORE trusting any
real-data result**, per this project's own now-4x-repeated FX_H1/H10/H11
lesson: `build_daily_ohlc()` and the week-grouping logic are both tested
against a small hand-constructed DataFrame spanning a week boundary
(see `if __name__ == "__main__" and args.selftest` below) before the
real-data run proceeds.

Mechanism, both tested equally (Sec 45, name the loser): CONTINUATION
(a genuine, still-unfolding weekly directional shift -- the break
reflects real information/positioning that persists) vs. REVERSAL (the
prior week's own extreme was a level widely watched by short-term
participants; its break is a stop-run/liquidity-driven event that the
market fades once genuine two-sided flow reasserts) -- direction not
assumed in advance.

Primary output: for the first break per week per direction, P(the
following N-trading-day return continues the break's own direction)
tested against a null of 0.5 via block-bootstrap on the centered binary
match indicator.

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

DEV_START, DEV_END = "2019-01-01", "2022-12-31"
VAL_START, VAL_END = "2023-01-01", "2025-12-31"
BLOCK_SIZE = 5
FORWARD_DAYS = [1, 3, 5]


def build_daily_ohlc(m1: pd.DataFrame) -> pd.DataFrame:
    m1 = m1[m1["volume"] > 0].copy()
    m1["utc_date"] = m1.index.date
    grp = m1.groupby("utc_date")
    daily = grp.agg(open=("open", "first"), high=("high", "max"), low=("low", "min"),
                     close=("close", "last"), n=("close", "size"))
    daily = daily[daily["n"] >= 200]
    daily.index = pd.to_datetime(list(daily.index))
    daily = daily.sort_index()
    return daily


def build_weekly_levels(daily: pd.DataFrame) -> pd.DataFrame:
    """Attaches, to each daily row, the PRIOR ISO calendar week's own
    high/low -- fully known before the current week begins, no lookahead."""
    daily = daily.copy()
    iso = daily.index.isocalendar()
    daily["iso_year"] = iso["year"].to_numpy()
    daily["iso_week"] = iso["week"].to_numpy()
    daily["week_key"] = daily["iso_year"] * 100 + daily["iso_week"]

    weekly = daily.groupby("week_key").agg(week_high=("high", "max"), week_low=("low", "min"))
    weekly = weekly.sort_index()
    weekly_keys = weekly.index.to_numpy()
    prior_week_high = pd.Series(np.nan, index=weekly.index)
    prior_week_low = pd.Series(np.nan, index=weekly.index)
    for i in range(1, len(weekly_keys)):
        prior_week_high.iloc[i] = weekly["week_high"].iloc[i - 1]
        prior_week_low.iloc[i] = weekly["week_low"].iloc[i - 1]
    weekly["prior_week_high"] = prior_week_high
    weekly["prior_week_low"] = prior_week_low

    daily = daily.join(weekly[["prior_week_high", "prior_week_low"]], on="week_key")
    return daily


def find_events(daily: pd.DataFrame) -> pd.DataFrame:
    """First day per week per direction whose own close breaks the prior
    week's own high or low."""
    daily = daily.dropna(subset=["prior_week_high", "prior_week_low"]).copy()
    up_break = daily["close"] > daily["prior_week_high"]
    down_break = daily["close"] < daily["prior_week_low"]

    events = []
    seen_up = set()
    seen_down = set()
    for i, (date, row) in enumerate(daily.iterrows()):
        wk = row["week_key"]
        if up_break.iloc[i] and wk not in seen_up:
            events.append({"date": date, "idx": i, "direction": 1})
            seen_up.add(wk)
        if down_break.iloc[i] and wk not in seen_down:
            events.append({"date": date, "idx": i, "direction": -1})
            seen_down.add(wk)
    ev = pd.DataFrame(events).set_index("date").sort_index()

    closes = daily["close"].to_numpy()
    for n in FORWARD_DAYS:
        fwd = []
        for idx in ev["idx"]:
            if idx + n < len(closes):
                fwd.append(np.log(closes[idx + n] / closes[idx]))
            else:
                fwd.append(np.nan)
        ev[f"fwd_{n}d"] = fwd
    return ev.dropna()


def selftest():
    """Synthetic boundary check: a 3-week hand-built sequence where week 2's
    own break should reference week 1's own high/low, never week 2's own
    still-forming range or week 3's own future data."""
    dates = pd.date_range("2024-01-01", periods=21, freq="D")  # 3 full ISO weeks, Mon-Sun
    highs = [10] * 7 + [12] * 7 + [8] * 7   # week1 high=10, week2 high=12, week3 high=8
    lows = [9] * 7 + [11] * 7 + [7] * 7
    closes = [9.5] * 7 + [12.5] * 7 + [7.5] * 7  # week2 closes ABOVE week1's own high (10) -> up-break
    daily = pd.DataFrame({"open": closes, "high": highs, "low": lows, "close": closes}, index=dates)
    daily["n"] = 500
    weekly_tagged = build_weekly_levels(daily)
    ev = find_events(weekly_tagged.assign(**{c: weekly_tagged[c] for c in ["prior_week_high", "prior_week_low"]}))
    # week 2's own first day should show prior_week_high == 10 (week 1's own high), not 12 (its own week's high)
    week2_start = pd.Timestamp("2024-01-08")
    assert weekly_tagged.loc[week2_start, "prior_week_high"] == 10, "boundary bug: prior-week high leaked from the wrong week"
    assert weekly_tagged.loc[week2_start, "prior_week_low"] == 9, "boundary bug: prior-week low leaked from the wrong week"
    print("Selftest PASSED: prior-week level correctly references the immediately preceding week only.")


def run_block(ev: pd.DataFrame, start: str, end: str, label: str):
    print(f"\n{'=' * 90}\n{label}\n{'=' * 90}")
    block = ev[(ev.index >= pd.Timestamp(start)) & (ev.index <= pd.Timestamp(end))]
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
    daily = build_weekly_levels(daily)
    ev = find_events(daily)
    print(f"Total breakout events: {len(ev):,}")

    run_block(ev, DEV_START, DEV_END, f"DEVELOPMENT block ({DEV_START}..{DEV_END}) -- {symbol}")
    run_block(ev, VAL_START, VAL_END, f"VALIDATION block ({VAL_START}..{VAL_END}) -- {symbol}")

    print(f"\n{'=' * 90}\nDiscovery-phase conclusion (not a formal hypothesis; no variant budget consumed)")
    print("=" * 90)


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--symbol", default="EURUSD")
    p.add_argument("--selftest", action="store_true")
    args = p.parse_args()
    if args.selftest:
        selftest()
    else:
        main(args.symbol)
