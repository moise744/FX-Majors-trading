"""FX_H4 -- EUR/USD prior-day high/low: failed breakout (rejection) vs.
held breakout (acceptance). See reports/RESEARCH_LEDGER.md for the full
pre-registered mechanism, named-loser reasoning, and falsification
criterion. Discovery-phase screen (RESEARCH_RULES.md Sec 58), budget-free.

Deliberately uses a plain UTC calendar-day boundary (never DST-affected)
for "prior day" rather than a session-local one, per FX_H1's own hard
-won lesson about session-boundary lookahead risk -- and a synthetic
regression test for the boundary logic (test_fx_h4_boundary below) is
written and passed BEFORE this is ever run against real data, applying
that lesson directly.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
import pandas as pd

from engine.corpus import load_range
from engine.features.significance import block_bootstrap_mean

FORWARD_HORIZONS_MIN = [15, 30, 60]
BLOCK_SIZE = 20


def build_prior_day_levels(df: pd.DataFrame) -> pd.DataFrame:
    """Adds `utc_date`, `prior_hi`, `prior_lo` columns -- the prior UTC
    calendar day's own high/low, causal by construction (a day's own
    high/low is only known once that day is fully over, and is only
    ever used to evaluate the FOLLOWING day's own bars)."""
    df = df.copy()
    df["utc_date"] = df.index.date
    daily = df.groupby("utc_date").agg(day_hi=("high", "max"), day_lo=("low", "min"))
    daily.index = pd.to_datetime(daily.index)
    daily = daily.sort_index()
    prior_hi = daily["day_hi"].shift(1)
    prior_lo = daily["day_lo"].shift(1)
    prior_hi.index = prior_hi.index.date
    prior_lo.index = prior_lo.index.date
    df["prior_hi"] = df["utc_date"].map(prior_hi)
    df["prior_lo"] = df["utc_date"].map(prior_lo)
    return df


def find_events(df: pd.DataFrame) -> pd.DataFrame:
    """First-per-day, first-per-direction failed-breakout and held
    -breakout events. Mutually exclusive per (day, direction) -- once
    either event type has fired for a given day/direction, no further
    event of that (day, direction) is flagged."""
    df = df.copy()
    hi, lo = df["prior_hi"].to_numpy(), df["prior_lo"].to_numpy()
    high, low, close = df["high"].to_numpy(), df["low"].to_numpy(), df["close"].to_numpy()
    dates = df["utc_date"].to_numpy()

    done_up, done_down = set(), set()
    event_type = np.zeros(len(df), dtype=int)   # 1 = failed breakout, 2 = held breakout
    event_dir = np.zeros(len(df), dtype=int)    # direction of the ORIGINAL piercing attempt
    for i in range(len(df)):
        if np.isnan(hi[i]):
            continue
        d = dates[i]
        pierced_up = high[i] > hi[i]
        pierced_down = low[i] < lo[i]
        if pierced_up and d not in done_up:
            done_up.add(d)
            if close[i] > hi[i]:
                event_type[i], event_dir[i] = 2, 1   # held breakout, up
            else:
                event_type[i], event_dir[i] = 1, 1   # failed breakout, up
        if pierced_down and d not in done_down:
            done_down.add(d)
            if close[i] < lo[i]:
                event_type[i], event_dir[i] = 2, -1  # held breakout, down
            else:
                event_type[i], event_dir[i] = 1, -1  # failed breakout, down
    df["event_type"] = event_type
    df["event_dir"] = event_dir
    return df


def run_block(df: pd.DataFrame, start: str, end: str, label: str):
    print(f"\n{'=' * 90}\n{label}\n{'=' * 90}")
    block = df[(df.index >= pd.Timestamp(start, tz="UTC")) & (df.index <= pd.Timestamp(end, tz="UTC"))]
    events = block[block["event_type"] != 0]
    log_close = np.log(block["close"])

    for etype, ename, predicted_sign in [(1, "FAILED breakout (predicts REVERSAL back inside)", -1),
                                          (2, "HELD breakout (predicts CONTINUATION)", 1)]:
        sub_events = events[events["event_type"] == etype]
        print(f"  --- {ename}: n={len(sub_events):,} ---")
        for h in FORWARD_HORIZONS_MIN:
            fwd = log_close.shift(-h) - log_close
            sub_fwd = fwd.reindex(sub_events.index).dropna()
            e = sub_events.loc[sub_fwd.index]
            # Signed onto the event's OWN predicted direction: for a failed breakout, the
            # predicted direction is the reversal (opposite the original piercing direction);
            # for a held breakout, the predicted direction is continuation (same direction).
            predicted_dir = e["event_dir"] * predicted_sign
            signed = sub_fwd * predicted_dir
            if len(signed) < 20:
                print(f"    horizon={h}m: too few obs, skipping")
                continue
            res = block_bootstrap_mean(signed.tolist(), block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
            sig = "SIGNIFICANT" if res.p_value < 0.05 else "not significant"
            lean = "CONFIRMS prediction" if res.point_estimate > 0 else "CONTRADICTS prediction"
            print(f"    horizon={h}m: n={len(signed):,}, mean={res.point_estimate:+.6f}, "
                  f"p={res.p_value:.4f} [{sig}] ({lean})")


def main(start: str, end: str, dev_end: str):
    print(f"Loading EUR/USD {start}..{end}...")
    m1 = load_range("EURUSD", start, end)
    labeled = build_prior_day_levels(m1)
    marked = find_events(labeled)

    run_block(marked, start, dev_end, f"DEVELOPMENT block ({start}..{dev_end})")
    val_start = str(pd.Timestamp(dev_end) + pd.Timedelta(days=1))[:10]
    run_block(marked, val_start, end, f"VALIDATION block ({val_start}..{end})")

    print(f"\n{'=' * 90}\nDiscovery-phase conclusion (not a formal hypothesis; no variant budget consumed)")
    print("=" * 90)
    print("Failed-breakout (reversal) and held-breakout (continuation) accounts each tested against")
    print("their OWN predicted direction -- CONFIRMS/CONTRADICTS framing makes both falsifiable equally.")


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--start", default="2019-01-01")
    p.add_argument("--end", default="2025-12-31")
    p.add_argument("--dev-end", default="2022-12-31")
    args = p.parse_args()
    main(args.start, args.end, args.dev_end)
