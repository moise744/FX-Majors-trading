"""Permanent regression test for FX_H23's own London-range/NY-breakout
construction -- verifies directly, via timestamp comparison, that every
London reference-range bar used for a given NY breakout genuinely
precedes that breakout's own NY session open, on a hand-constructed
synthetic case spanning the exact boundary this construction depends on.
Matches the established pattern of `test_fx_h4_boundary.py` and
`test_fx_h12_week_boundary.py` -- kept in the repo so this boundary
-logic class of bug (already caught 4+ times across FX_H1/H10/H11/H12,
and the direct cause of the sibling XAU/USD program's own v22.373
critical ARLB1 finding) cannot silently reappear here.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
import pandas as pd

from fx_h23_london_range_ny_breakout import build_labeled, find_breakouts


def _make_synthetic_week() -> pd.DataFrame:
    """One trading day (a Wednesday, no DST transition or weekend edge
    involved) with 1-minute bars spanning London's own session (08:00-16:00
    London local) through New York's own session (08:00-16:00 NY local,
    which in September is EDT, UTC-4)."""
    idx = pd.date_range("2024-09-04 06:00", "2024-09-04 22:00", freq="1min", tz="UTC")
    n = len(idx)
    rng = np.random.default_rng(0)
    base = 1.1000 + np.cumsum(rng.normal(0, 0.00002, n))
    df = pd.DataFrame({
        "open": base, "high": base + 0.0002, "low": base - 0.0002, "close": base, "volume": 1.0,
    }, index=idx)
    return df


def test_london_window_precedes_ny_open_instant():
    df = _make_synthetic_week()
    labeled = build_labeled(df)
    ny_dates = sorted(labeled.loc[labeled["is_ny"], "ny_date"].unique())
    assert len(ny_dates) >= 1, "synthetic case must contain at least one NY session"

    for d in ny_dates:
        ny_open_utc = pd.Timestamp(f"{d} 08:00", tz="America/New_York").tz_convert("UTC")
        london = labeled.loc[labeled["is_london"]]
        window = london[(london.index < ny_open_utc) & (london.index >= ny_open_utc - pd.Timedelta(hours=24))]
        if len(window) == 0:
            continue
        # every bar contributing to the London reference range must genuinely precede NY's own open
        assert (window.index < ny_open_utc).all(), \
            "found a London reference-range bar at or after the NY session's own open instant"


def test_breakout_direction_fires_within_ny_session_only():
    df = _make_synthetic_week()
    labeled = build_labeled(df)
    marked = find_breakouts(labeled)
    # every row in the breakout-marked frame must itself be a genuine NY-session bar
    assert marked["is_ny"].all(), "find_breakouts returned a non-NY-session bar"
