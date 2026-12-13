"""FX_H1 -- EUR/USD Asian-range breakout at London open: continuation vs.
reversal. See reports/RESEARCH_LEDGER.md for the full pre-registered
mechanism, named-loser reasoning, and falsification criterion. Discovery
-phase screen (RESEARCH_RULES.md Sec 58), budget-free.

Both directions (continuation and reversal) are tested with equal
seriousness -- this is explicitly not an assumption that the popular
"Judas swing" retail narrative's own reversal direction is correct.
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
BLOCK_SIZE = 20  # roughly a week of daily non-overlapping events


def build_labeled(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    tokyo_local = to_local_time(df.index, "Asia/Tokyo")
    london_local = to_local_time(df.index, "Europe/London")
    df["tokyo_time"] = tokyo_local.time
    df["tokyo_date"] = tokyo_local.date
    df["london_time"] = london_local.time
    df["london_date"] = london_local.date
    df["is_asian"] = (df["tokyo_time"] >= pd.Timestamp("00:00").time()) & \
                      (df["tokyo_time"] < pd.Timestamp("08:00").time())
    df["is_london"] = (df["london_time"] >= pd.Timestamp("08:00").time()) & \
                       (df["london_time"] < pd.Timestamp("16:00").time())
    return df


def find_breakouts(df: pd.DataFrame) -> pd.DataFrame:
    # BUG #1, CAUGHT AND FIXED (RESEARCH_RULES.md Sec 57/99): the original version keyed the Asian
    # range by the LONDON-local calendar date its own bars happen to fall on. Tokyo 00:00-08:00
    # is UTC/London PREVIOUS-day 15:00-23:00 -- so that naive key was off by one day from the
    # London session that should actually reference it, a genuine lookahead (a London session
    # matched against Asian data that, in real time, partly occurred AFTER it).
    #
    # BUG #2, CAUGHT WHILE VERIFYING THE FIX FOR BUG #1 (a regression test, scripts/
    # test_session_boundary.py, caught it directly): a "match to the next chronological
    # is_london-labeled bar" heuristic is ALSO wrong, because the Asian window (Tokyo 00:00-08:00
    # = UTC previous-day 15:00-23:00) and the London window (London-local 08:00-16:00) genuinely
    # OVERLAP for a full UTC hour during GMT/winter (London's own session runs UTC 08:00-16:00 in
    # winter, so its own last hour, 15:00-16:00 UTC, coincides exactly with the first hour of the
    # NEXT Tokyo day's Asian session). During that overlap hour a bar is simultaneously
    # is_asian==True and is_london==True by the boolean definitions above -- "next labeled bar"
    # is ambiguous exactly there, and silently picks up the CURRENT, already-open London session
    # instead of the genuinely next, not-yet-started one.
    #
    # FIX: sidestep the ambiguous boolean labels entirely for this specific computation. For each
    # London calendar date, compute its own session-open instant EXACTLY (DST-aware, via a real
    # timezone conversion of that specific date's own 08:00 London-local wall-clock time to UTC)
    # and take the Asian range as whatever is_asian-labeled bars fall in the 24 hours strictly
    # before that exact instant -- correct by construction, no reliance on comparing labels.
    df = df.copy()
    london_dates = sorted(df.loc[df["is_london"], "london_date"].unique())
    session_open_utc = {
        d: pd.Timestamp(f"{d} 08:00", tz="Europe/London").tz_convert("UTC") for d in london_dates
    }

    asian = df.loc[df["is_asian"]]
    asian_hi, asian_lo = {}, {}
    for d, open_utc in session_open_utc.items():
        window = asian[(asian.index < open_utc) & (asian.index >= open_utc - pd.Timedelta(hours=24))]
        if len(window) > 0:
            asian_hi[d] = window["high"].max()
            asian_lo[d] = window["low"].min()

    london = df.loc[df["is_london"]].copy()
    london["asian_hi"] = london["london_date"].map(asian_hi)
    london["asian_lo"] = london["london_date"].map(asian_lo)

    closes = london["close"].to_numpy()
    hi, lo = london["asian_hi"].to_numpy(), london["asian_lo"].to_numpy()
    dates = london["london_date"].to_numpy()
    broke_up, broke_down = set(), set()
    direction = np.zeros(len(london), dtype=int)
    for i in range(len(london)):
        if np.isnan(hi[i]):
            continue
        d = dates[i]
        if closes[i] > hi[i] and d not in broke_up:
            direction[i] = 1
            broke_up.add(d)
        if closes[i] < lo[i] and d not in broke_down:
            direction[i] = -1
            broke_down.add(d)
    london["break_dir"] = direction
    return london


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
        res = block_bootstrap_mean(signed.tolist(), block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
        sig = "SIGNIFICANT" if res.p_value < 0.05 else "not significant"
        lean = "CONTINUATION" if res.point_estimate > 0 else "REVERSAL"
        print(f"    horizon={h}m: n={len(signed):,}, mean={res.point_estimate:+.6f}, "
              f"p={res.p_value:.4f} [{sig}] ({lean}-leaning)")


def main(start: str, end: str, dev_end: str):
    print(f"Loading EUR/USD {start}..{end}...")
    full = load_range("EURUSD", start, end)
    print(f"  {len(full):,} bars loaded")

    run_block(full, start, dev_end, f"DEVELOPMENT block ({start}..{dev_end})")
    val_start = str(pd.Timestamp(dev_end) + pd.Timedelta(days=1))[:10]
    run_block(full, val_start, end, f"VALIDATION block ({val_start}..{end})")

    print(f"\n{'=' * 90}\nDiscovery-phase conclusion (not a formal hypothesis; no variant budget consumed)")
    print("=" * 90)
    print("Continuation and reversal tested with equal seriousness (Sec 7/71) -- no assumption")
    print("that the popular 'Judas swing' retail narrative's own reversal direction is correct.")


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--start", default="2019-01-01")
    p.add_argument("--end", default="2020-12-31")
    p.add_argument("--dev-end", default="2019-12-31")
    args = p.parse_args()
    main(args.start, args.end, args.dev_end)
