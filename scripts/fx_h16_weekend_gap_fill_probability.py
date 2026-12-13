"""FX_H16 -- EUR/USD and GBP/USD weekend gap fill: does the Friday-close
-to-Monday-open gap (the market's own longest routine closure) tend to
FILL (revert) or EXTEND (continue) once Monday trading resumes?

Genuinely fresh mechanism, distinct from every prior FX_H1-H15 screen --
none test the specific Friday-to-Monday closure gap (FX_H1 tested a
same-day Asian-range/London-open transition; FX_H4/H12 tested prior-day
/prior-week LEVELS, not a point-to-point closure gap; FX_H9/H15 tested
ordinary daily lag-1 continuation, not a gap specifically). Mirrors the
sibling MNQ program's own already-tested weekend-gap-fill screen
(v22.43, MARGINAL for the weekday-ex-Monday subset; the WEEKEND subset
itself was NULL there) as an independent, freshly-built FX test -- no
assumption that result transfers; FX's own weekend closure (all majors
halt trading, unlike MNQ's own nearly-continuous Sunday-evening Globex
reopen) is a structurally different, arguably more genuine liquidity
discontinuity, worth testing fresh rather than assumed to behave the
same way.

No new date/session-boundary arithmetic of the class already caught
4x in this project (FX_H1/H10/H11/H12): Friday's own close and the
following Monday's own open are both plain UTC-calendar-day boundaries,
already in unambiguous chronological order (Friday necessarily precedes
Monday) -- reuses FX_H12's own `build_daily_ohlc()` verbatim, no
tokyo/london same-date pairing of the kind that caused the sibling MNQ
program's own critical XAUUSD_ARLB1 lookahead bug (v22.373).

Mechanism, both tested equally (Sec 45, name the loser): FILL/REVERSION
(the weekend close reflects the last, often thin, pre-close positioning
and/or a stale reference price; Monday's own resumption of full two-
sided liquidity reprices back toward genuine fair value) vs. EXTEND/
GAP-AND-GO (the gap reflects genuine information that accumulated over
the weekend -- news, other markets moving, central-bank commentary --
that Monday's session continues to price in) -- direction not assumed
in advance.

Primary output: P(Monday's own forward return matches the gap's own
direction, i.e. EXTENDS) at 1-day (Monday only) and 3-day (Monday
through Wednesday) horizons, tested against a null of 0.5 via block
-bootstrap on the centered binary match indicator. Mean signed return
reported alongside as effect-size context, not the primary test, per
this project's own now-standing conditional-directional-probability
convention (mirroring the sibling MNQ program's own v22.385 framing,
adopted here by choice for consistency of reporting).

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
BLOCK_SIZE = 5  # ~5 consecutive weekly gap events, roughly a quarter
FORWARD_TRADING_DAYS = [1, 3]  # 1 = Monday only, 3 = Monday..Wednesday


def build_weekend_gaps(daily: pd.DataFrame) -> pd.DataFrame:
    """For each Friday row immediately followed (in the daily trading
    -day index, skipping any Monday holiday) by a genuine Monday row,
    computes the weekend gap and the forward return(s) from Monday's
    own open. Fully causal: Friday's close necessarily precedes
    Monday's open in real time, no boundary ambiguity possible."""
    daily = daily.copy()
    daily["weekday"] = daily.index.day_name()
    idx = daily.index.to_numpy()
    n = len(daily)
    closes = daily["close"].to_numpy()
    opens = daily["open"].to_numpy()
    weekdays = daily["weekday"].to_numpy()

    rows = []
    for i in range(n - 1):
        if weekdays[i] != "Friday":
            continue
        j = i + 1
        if weekdays[j] != "Monday":
            continue  # the next trading day wasn't a genuine Monday (e.g. Mon holiday) -- skip
        gap = np.log(opens[j] / closes[i])
        rec = {"friday_date": idx[i], "monday_date": idx[j], "gap": gap}
        for h in FORWARD_TRADING_DAYS:
            fwd_j = j + h - 1  # h=1 -> Monday's own close; h=3 -> Wednesday's own close
            if fwd_j >= n:
                rec[f"fwd_{h}d"] = np.nan
                continue
            rec[f"fwd_{h}d"] = np.log(closes[fwd_j] / opens[j])
        rows.append(rec)

    events = pd.DataFrame(rows).set_index("monday_date")
    events["direction"] = np.sign(events["gap"])
    events = events[events["direction"] != 0]
    return events.dropna(subset=[f"fwd_{h}d" for h in FORWARD_TRADING_DAYS])


def run_block(events: pd.DataFrame, start: str, end: str, label: str):
    print(f"\n{'=' * 90}\n{label}\n{'=' * 90}")
    block = events[(events.index >= pd.Timestamp(start)) & (events.index <= pd.Timestamp(end))]
    print(f"  n weekend-gap events: {len(block):,}")
    if len(block) < 30:
        print("  too few obs, skipping")
        return
    for h in FORWARD_TRADING_DAYS:
        fwd_signed = block[f"fwd_{h}d"] * block["direction"]  # positive = EXTEND, negative = FILL
        match_extend = (fwd_signed > 0).astype(int)
        centered_match = (match_extend - 0.5).tolist()
        res = block_bootstrap_mean(centered_match, block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
        p_extend = res.point_estimate + 0.5
        ret_res = block_bootstrap_mean(fwd_signed.tolist(), block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
        sig = "SIGNIFICANT" if res.p_value < 0.05 else "not significant"
        label_h = "Monday only" if h == 1 else f"Mon-{'Wed' if h == 3 else h}"
        print(f"  {h}d ({label_h}): P(EXTEND)={p_extend:.3f}, p(vs 0.5)={res.p_value:.4f} [{sig}], "
              f"mean signed return={ret_res.point_estimate:+.6f} (p={ret_res.p_value:.4f})")


def main(symbol: str):
    print(f"Loading {symbol} 1-minute corpus (2019-2025)...")
    m1 = load_range(symbol, "2019-01-01", "2025-12-31")
    daily = build_daily_ohlc(m1)
    events = build_weekend_gaps(daily)
    print(f"Total weekend-gap events (Fri->genuine Mon): {len(events):,}")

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
