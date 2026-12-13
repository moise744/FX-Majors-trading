"""FX_H31 -- EUR/USD and GBP/USD: is there an abnormal drift in the
~24 hours immediately preceding a scheduled FOMC rate decision (2:00pm
ET), relative to an ordinary, non-FOMC 24-hour window -- the FX analogue
of the Lucca & Moench (2015) "Pre-FOMC Announcement Drift" finding
already tested (and found MARGINAL -- a genuine near-miss) on the
sibling MNQ program's own equity-index-futures data (v22.66)?

Genuinely fresh mechanism family for THIS program (calendar/event
-driven, not price-derived) and fourth new data source under RESEARCH_RULES.md
v1.3's own Sec 0.5 philosophy. The proposed mechanism for FX is
distinct from the original equity-market account (a documented pre
-announcement risk-premium/positioning effect in stocks) -- for FX, a
plausible USD-specific account is that participants reduce risk/unwind
carry positions ahead of a genuinely uncertain policy event, mechanically
tending to see safe-haven/funding-currency (USD) demand rise into the
announcement, which would show up as EUR/USD, GBP/USD WEAKNESS
(dollar strength) in the pre-announcement window specifically -- tested
alongside the mechanically opposite account (a genuine anticipatory
reaction to the expected policy direction, sign not assumed) with equal
seriousness.

**Data source, `OHLC+calendar`**: FOMC statement dates, read-only reused
from the sibling MNQ/XAU-USD program's own already-downloaded corpus
(`C:\\Users\\USER\\Desktop\\MNQ-Futures-trading\\data\\external_macro\\
fomc_meeting_dates.csv`, 149 scheduled meetings 2008-2026) -- an
engineering-judgment reuse (RESEARCH_RULES.md Sec 106.3). Unlike COT data, a
scheduled FOMC decision date and its own 2:00pm ET announcement time are
known publicly, in advance, well before the event itself -- there is no
publish-lag/causal-availability question of the CFTC-report kind; the
only discipline required is using the CORRECT decision timestamp (2:00pm
ET, standard for a regularly scheduled FOMC decision) and never any
information from the announcement's own content (dropped from the
construction entirely -- this screen tests only the PRE-announcement
window's own price action, never the decision's own outcome).

**Causal-safety verification performed before trusting any real-data
result** (Sec 0.5.6/this project's own FX_H1/H23 lesson, applied
proactively): the exact UTC instant for each FOMC decision is computed
via a genuine timezone-aware conversion (`pd.Timestamp(..., tz=
"America/New_York").tz_convert("UTC")`, the identical proven technique
already used at FX_H1/FX_H23), and the pre-announcement window is
defined as the 24 hours STRICTLY BEFORE that instant -- verified by
direct inspection of a handful of computed instants against known FOMC
meeting dates/times before running the full sample (see `if __name__ ==
"__main__" and args.selftest` below).

Mechanism, both tested equally (Sec 45, name the loser): DOLLAR-DEMAND
/RISK-REDUCTION (participants reduce risk and/or unwind carry positions
ahead of a genuinely uncertain policy event, USD-supportive, predicting
EUR/USD and GBP/USD WEAKNESS in the pre-announcement window) vs.
ANTICIPATORY-POSITIONING (a genuine, still-forming market view about the
expected policy direction shows up as directional drift of either sign,
not assumed in advance) -- tested via a plain two-sided mean-drift
comparison against a matched non-FOMC control population, no directional
sign assumed for the primary test itself.

Primary output: mean 24-hour drift in the pre-FOMC window vs. the mean
24-hour drift across an equally-sized matched control population of
ordinary (non-FOMC) 24-hour windows ending at the identical clock time
(2:00pm ET) on other weekdays, tested via `block_bootstrap_difference`.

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
from engine.features.significance import block_bootstrap_difference

FOMC_PATH = Path(r"C:\Users\USER\Desktop\MNQ-Futures-trading\data\external_macro\fomc_meeting_dates.csv")
ANNOUNCEMENT_LOCAL_TIME = "14:00"  # 2:00pm ET, standard scheduled FOMC decision time
BLOCK_SIZE = 1  # each event is already a full independent 24h window; minimal residual overlap


def load_fomc_instants() -> list[pd.Timestamp]:
    df = pd.read_csv(FOMC_PATH, parse_dates=["fomc_statement_date"])
    instants = []
    for d in df["fomc_statement_date"]:
        local = pd.Timestamp(f"{d.date()} {ANNOUNCEMENT_LOCAL_TIME}", tz="America/New_York")
        instants.append(local.tz_convert("UTC"))
    return sorted(instants)


class FastLookup:
    """Precomputed sorted timestamp/close arrays for O(log n) binary
    -search window-return lookups, instead of re-filtering the full
    1-minute DataFrame with a boolean mask on every single event (which
    is what made the first version of this script too slow to finish
    within a normal foreground timeout on a multi-million-row corpus)."""

    def __init__(self, m1: pd.DataFrame):
        # m1.index is tz-aware (UTC); `.to_numpy()` on a tz-aware DatetimeIndex
        # returns an OBJECT array of Timestamp instances, not a true
        # datetime64 array -- caught when np.searchsorted raised a
        # tz-naive-vs-tz-aware comparison error on first run. Since the
        # index is already UTC, `tz_localize(None)` correctly strips the
        # tz label (no conversion needed) to get a genuine, fast
        # datetime64[ns] array for binary search.
        self.index = m1.index.tz_localize(None).to_numpy()
        self.closes = m1["close"].to_numpy()

    def window_return(self, end_instant: pd.Timestamp) -> float:
        end64 = end_instant.tz_convert("UTC").to_datetime64()
        start64 = end64 - np.timedelta64(24, "h")
        pre_pos = np.searchsorted(self.index, start64, side="left") - 1
        end_pos = np.searchsorted(self.index, end64, side="left") - 1
        if pre_pos < 0 or end_pos < 0 or end_pos <= pre_pos:
            return np.nan
        return float(np.log(self.closes[end_pos] / self.closes[pre_pos]))


def build_fomc_returns(lookup: FastLookup, instants: list[pd.Timestamp], start: str, end: str) -> pd.Series:
    lo, hi = pd.Timestamp(start, tz="UTC"), pd.Timestamp(end, tz="UTC") + pd.Timedelta(days=1)
    vals = {}
    for inst in instants:
        if not (lo <= inst < hi):
            continue
        r = lookup.window_return(inst)
        if not np.isnan(r):
            vals[inst] = r
    return pd.Series(vals)


def build_control_returns(lookup: FastLookup, fomc_instants: list[pd.Timestamp], start: str, end: str) -> pd.Series:
    """Every weekday's own 2:00pm-ET-ending 24h window in the block,
    EXCLUDING actual FOMC days and the day immediately after one (to
    avoid a control window silently straddling the announcement itself)."""
    lo, hi = pd.Timestamp(start, tz="UTC"), pd.Timestamp(end, tz="UTC")
    fomc_dates = {inst.tz_convert("America/New_York").date() for inst in fomc_instants}
    excluded_dates = set()
    for d in fomc_dates:
        excluded_dates.add(d)
        excluded_dates.add(d + pd.Timedelta(days=1))

    vals = {}
    cur = lo
    while cur <= hi:
        local_date = cur.tz_convert("America/New_York").date()
        if local_date.weekday() < 5 and local_date not in excluded_dates:
            inst = pd.Timestamp(f"{local_date} {ANNOUNCEMENT_LOCAL_TIME}", tz="America/New_York").tz_convert("UTC")
            r = lookup.window_return(inst)
            if not np.isnan(r):
                vals[inst] = r
        cur += pd.Timedelta(days=1)
    return pd.Series(vals)


def run_block(lookup: FastLookup, instants: list[pd.Timestamp], start: str, end: str, label: str):
    print(f"\n{'=' * 90}\n{label}\n{'=' * 90}")
    fomc_ret = build_fomc_returns(lookup, instants, start, end)
    control_ret = build_control_returns(lookup, instants, start, end)
    print(f"  n FOMC windows: {len(fomc_ret)}, n control windows: {len(control_ret)}")
    if len(fomc_ret) < 10 or len(control_ret) < 60:
        print("  too few obs, skipping")
        return

    print(f"  mean FOMC-window return: {fomc_ret.mean():+.6f}")
    print(f"  mean control-window return: {control_ret.mean():+.6f}")
    res = block_bootstrap_difference(
        fomc_ret.tolist(), control_ret.tolist(),
        block_size_a=BLOCK_SIZE, block_size_b=5, n_bootstrap=3000, seed=0,
    )
    sig = "SIGNIFICANT" if res.p_value < 0.05 else "not significant"
    print(f"  difference (FOMC - control): {res.point_estimate:+.6f}, p={res.p_value:.4f} [{sig}]")


def main(symbol: str):
    print(f"Loading {symbol} 1-minute corpus (2019-2025)...")
    m1 = load_range(symbol, "2019-01-01", "2025-12-31")
    print("Loading FOMC meeting dates (read-only, sibling project)...")
    instants = load_fomc_instants()
    print(f"  {len(instants)} total scheduled FOMC decision instants "
          f"({instants[0].date()} .. {instants[-1].date()})")
    lookup = FastLookup(m1)

    run_block(lookup, instants, "2019-01-01", "2022-12-31", f"DEVELOPMENT block -- {symbol}")
    run_block(lookup, instants, "2023-01-01", "2025-12-31", f"VALIDATION block -- {symbol}")

    print(f"\n{'=' * 90}\nDiscovery-phase conclusion (not a formal hypothesis; no variant budget consumed)")
    print("=" * 90)


def selftest():
    """Direct inspection of a handful of computed FOMC instants against
    known meeting dates/times -- run BEFORE trusting any real-data
    result, per this project's own FX_H1/H23 synthetic-boundary-check
    discipline."""
    instants = load_fomc_instants()
    print(f"Loaded {len(instants)} FOMC instants. First 3 and last 3:")
    for inst in instants[:3] + instants[-3:]:
        local = inst.tz_convert("America/New_York")
        print(f"  UTC={inst} <-> NY local={local} (expect 14:00 NY local, weekday)")
        assert local.hour == 14 and local.minute == 0, "FOMC instant is not 14:00 NY local -- BUG"
        assert local.weekday() < 5, "FOMC instant fell on a weekend -- BUG"
    # DST sanity check: a January meeting (EST, UTC-5) should convert to 19:00 UTC;
    # a June meeting (EDT, UTC-4) should convert to 18:00 UTC.
    for inst in instants:
        local = inst.tz_convert("America/New_York")
        if local.month == 1:
            assert inst.hour == 19, f"January FOMC instant {inst} not 19:00 UTC (EST) -- BUG"
        if local.month == 6:
            assert inst.hour == 18, f"June FOMC instant {inst} not 18:00 UTC (EDT) -- BUG"
    print("selftest PASSED: all instants are 14:00 NY local, correct EST/EDT UTC offset, no weekend hits.")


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
