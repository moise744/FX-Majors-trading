"""FX_H23 -- EUR/USD and GBP/USD: does the London session's own high/low
range, broken at the New York session's own open, tend to CONTINUE
(hold and extend) or REVERSE (a stop-run the market fades) -- the
mirror-image session-transition pair to FX_H1's own already-tested
Asian-range/London-open construction.

Genuinely fresh session-transition mechanism, distinct from every prior
FX_H1-H22 screen -- FX_H1 tested the Asian-range/London-open pair
(NULL/lesson-learned on the exact session-boundary lookahead bug class);
FX_H10 tested London's own NET DIRECTION predicting NY (a full-session
directional handoff, not a range-breakout mechanism, already NULL). This
is the first screen testing whether London's own RANGE, as a reference
level, is broken and faded/extended at the NY open specifically. Mirrors
the sibling XAU/USD program's own already-tested London-range/NY
-breakout screen (v22.70, NULL on gold -- neither session-transition pair
beyond Asian-to-London showed a detectable effect there) as an
independent, freshly-built FX test -- no assumption that result
transfers across instruments.

**Causal-safety discipline applied directly, following FX_H1's own
corrected technique exactly** -- not a categorical `session_label()`
join on the same UTC/local calendar date (the exact lookahead-bug class
already caught twice in this project, and the confirmed root cause of
the sibling XAU/USD program's own v22.373 critical `XAUUSD_ARLB1`
ARTIFACT finding): for each New York-local calendar date, the NY
session's own exact open instant is computed via a real, DST-aware
timezone conversion (`America/New_York` 08:00 local -> UTC); London's
own reference range is then taken as the high/low of every is_london
-labeled bar falling strictly within the 24 hours immediately BEFORE
that exact instant -- a direct timestamp-window computation, never a
same-date categorical label match, so no ambiguity about which
session's own bars precede which is possible by construction.

Mechanism, both tested equally (Sec 45, name the loser): CONTINUATION
(NY's larger, deeper liquidity pool genuinely extends a level London's
own session had already tested, rather than merely running stops) vs.
REVERSAL/fade (NY's own opening participants sweep London's own
range-boundary resting orders before reversing, the "Judas swing"
account already tested for the Asian-to-London pair at FX_H1) -- neither
assumed in advance.

Primary output: P(the forward 15/30/60-minute return, from the breakout
bar's own close, continues the breakout's own direction) tested against
a null of 0.5 via block-bootstrap on the centered binary match
indicator. Mean signed return reported alongside as effect-size context.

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
from engine.features.sessions import to_local_time
from engine.features.significance import block_bootstrap_mean

FORWARD_HORIZONS_MIN = [15, 30, 60]
BLOCK_SIZE = 20


def build_labeled(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    london_local = to_local_time(df.index, "Europe/London")
    ny_local = to_local_time(df.index, "America/New_York")
    df["london_time"] = london_local.time
    df["ny_time"] = ny_local.time
    df["ny_date"] = ny_local.date
    df["is_london"] = (df["london_time"] >= pd.Timestamp("08:00").time()) & \
                       (df["london_time"] < pd.Timestamp("16:00").time())
    df["is_ny"] = (df["ny_time"] >= pd.Timestamp("08:00").time()) & \
                  (df["ny_time"] < pd.Timestamp("16:00").time())
    return df


def find_breakouts(df: pd.DataFrame) -> pd.DataFrame:
    """Mirrors FX_H1's own corrected, timestamp-exact technique verbatim:
    for each NY calendar date, compute the exact session-open instant,
    then take the immediately preceding 24 hours of is_london-labeled
    bars as the reference range -- a direct window computation, never a
    same-date categorical label match."""
    df = df.copy()
    ny_dates = sorted(df.loc[df["is_ny"], "ny_date"].unique())
    session_open_utc = {
        d: pd.Timestamp(f"{d} 08:00", tz="America/New_York").tz_convert("UTC") for d in ny_dates
    }

    london = df.loc[df["is_london"]]
    london_hi, london_lo = {}, {}
    for d, open_utc in session_open_utc.items():
        window = london[(london.index < open_utc) & (london.index >= open_utc - pd.Timedelta(hours=24))]
        if len(window) > 0:
            london_hi[d] = window["high"].max()
            london_lo[d] = window["low"].min()

    ny = df.loc[df["is_ny"]].copy()
    ny["london_hi"] = ny["ny_date"].map(london_hi)
    ny["london_lo"] = ny["ny_date"].map(london_lo)

    closes = ny["close"].to_numpy()
    hi, lo = ny["london_hi"].to_numpy(), ny["london_lo"].to_numpy()
    dates = ny["ny_date"].to_numpy()
    broke_up, broke_down = set(), set()
    direction = np.zeros(len(ny), dtype=int)
    for i in range(len(ny)):
        if np.isnan(hi[i]):
            continue
        d = dates[i]
        if closes[i] > hi[i] and d not in broke_up:
            direction[i] = 1
            broke_up.add(d)
        if closes[i] < lo[i] and d not in broke_down:
            direction[i] = -1
            broke_down.add(d)
    ny["break_dir"] = direction
    return ny


def run_block(full: pd.DataFrame, start: str, end: str, label: str):
    print(f"\n{'=' * 90}\n{label}\n{'=' * 90}")
    block = full[(full.index >= pd.Timestamp(start, tz="UTC")) & (full.index <= pd.Timestamp(end, tz="UTC"))]
    labeled = build_labeled(block)
    marked = find_breakouts(labeled)
    events = marked[marked["break_dir"] != 0]
    print(f"  n breakout events: {len(events):,} ({(events['break_dir']==1).sum():,} up, "
          f"{(events['break_dir']==-1).sum():,} down)")
    if len(events) < 20:
        print("  too few events, skipping")
        return

    log_close = np.log(block["close"])
    for h in FORWARD_HORIZONS_MIN:
        fwd = log_close.shift(-h) - log_close
        sub_fwd = fwd.reindex(events.index).dropna()
        e = events.loc[sub_fwd.index]
        signed = sub_fwd * e["break_dir"]
        match = (signed > 0).astype(int)
        centered_match = (match - 0.5).tolist()
        res = block_bootstrap_mean(centered_match, block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
        p_continuation = res.point_estimate + 0.5
        ret_res = block_bootstrap_mean(signed.tolist(), block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
        sig = "SIGNIFICANT" if res.p_value < 0.05 else "not significant"
        print(f"    horizon={h}m: n={len(signed):,}, P(continuation)={p_continuation:.3f}, "
              f"p={res.p_value:.4f} [{sig}], mean signed return={ret_res.point_estimate:+.6f} "
              f"(p={ret_res.p_value:.4f})")


def main(symbol: str):
    print(f"Loading {symbol} 1-minute corpus (2019-2025)...")
    full = load_range(symbol, "2019-01-01", "2025-12-31")
    print(f"  {len(full):,} bars loaded")

    run_block(full, "2019-01-01", "2022-12-31", f"DEVELOPMENT block (2019-01-01..2022-12-31) -- {symbol}")
    run_block(full, "2023-01-01", "2025-12-31", f"VALIDATION block (2023-01-01..2025-12-31) -- {symbol}")

    print(f"\n{'=' * 90}\nDiscovery-phase conclusion (not a formal hypothesis; no variant budget consumed)")
    print("=" * 90)


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--symbol", default="EURUSD")
    args = p.parse_args()
    main(args.symbol)
