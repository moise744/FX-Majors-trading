"""FX_H7 -- EUR/USD NFP release: initial reaction vs. secondary response.
See reports/RESEARCH_LEDGER.md for the full pre-registered mechanism and
falsification criterion. Discovery-phase screen (RESEARCH_RULES.md Sec 58),
budget-free. This program's first macro-information-arrival test.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
import pandas as pd

from engine.corpus import load_range
from engine.features.significance import block_bootstrap_mean

CALENDAR_PATH = Path(__file__).resolve().parent.parent / "data" / "econ_calendar" / "nfp_release_dates.csv"
INITIAL_WINDOW_MIN = 5
SECONDARY_WINDOW_MIN = 60
BLOCK_SIZE = 5


def load_release_instants_utc(calendar_path: Path = CALENDAR_PATH, release_time: str = "08:30") -> pd.DatetimeIndex:
    """Release = `release_time` America/New_York on each release date in
    `calendar_path`, converted to UTC (DST-aware -- verified by
    scripts/test_fx_h7_nfp_timing.py). Parameterized so FX_H8 (CPI) can
    reuse this identical, already-regression-tested conversion against a
    different calendar file, not a re-implementation."""
    cal = pd.read_csv(calendar_path, parse_dates=["release_date"])
    local = cal["release_date"].dt.strftime("%Y-%m-%d") + f" {release_time}"
    ts_ny = pd.to_datetime(local).dt.tz_localize("America/New_York")
    return pd.DatetimeIndex(ts_ny.dt.tz_convert("UTC"))


def run_block(m1: pd.DataFrame, release_instants: pd.DatetimeIndex, start: str, end: str, label: str):
    print(f"\n{'=' * 90}\n{label}\n{'=' * 90}")
    releases = release_instants[(release_instants >= pd.Timestamp(start, tz="UTC")) &
                                 (release_instants <= pd.Timestamp(end, tz="UTC"))]
    print(f"  n NFP releases in this block: {len(releases)}")

    log_close = np.log(m1["close"])
    initial_reactions, secondary_responses = [], []
    for t0 in releases:
        try:
            p0 = log_close.asof(t0)
            p_initial = log_close.asof(t0 + pd.Timedelta(minutes=INITIAL_WINDOW_MIN))
            p_secondary = log_close.asof(t0 + pd.Timedelta(minutes=INITIAL_WINDOW_MIN + SECONDARY_WINDOW_MIN))
            if pd.isna(p0) or pd.isna(p_initial) or pd.isna(p_secondary):
                continue
            initial = p_initial - p0
            secondary = p_secondary - p_initial
            if initial == 0:
                continue
            initial_reactions.append(np.sign(initial))
            secondary_responses.append(secondary * np.sign(initial))
        except Exception:
            continue

    n = len(secondary_responses)
    print(f"  n usable events: {n}")
    if n < 15:
        print("  too few events, skipping")
        return
    res = block_bootstrap_mean(secondary_responses, block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
    sig = "SIGNIFICANT" if res.p_value < 0.05 else "not significant"
    lean = "CONTINUATION" if res.point_estimate > 0 else "REVERSAL"
    print(f"  secondary response (signed onto initial reaction's own direction): "
          f"mean={res.point_estimate:+.6f}, p={res.p_value:.4f} [{sig}] ({lean}-leaning)")


def main(start: str, end: str, dev_end: str):
    print(f"Loading EUR/USD {start}..{end}...")
    m1 = load_range("EURUSD", start, end)
    releases = load_release_instants_utc()

    run_block(m1, releases, start, dev_end, f"DEVELOPMENT block ({start}..{dev_end})")
    val_start = str(pd.Timestamp(dev_end) + pd.Timedelta(days=1))[:10]
    run_block(m1, releases, val_start, end, f"VALIDATION block ({val_start}..{end})")

    print(f"\n{'=' * 90}\nDiscovery-phase conclusion (not a formal hypothesis; no variant budget consumed)")
    print("=" * 90)
    print("Continuation and reversal tested with equal seriousness (Sec 7/71).")


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--start", default="2019-01-01")
    p.add_argument("--end", default="2024-12-31")
    p.add_argument("--dev-end", default="2022-12-31")
    args = p.parse_args()
    main(args.start, args.end, args.dev_end)
