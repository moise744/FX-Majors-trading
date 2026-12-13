"""Regression test for FX_H7's own NFP release-time conversion (08:30
America/New_York -> UTC), run BEFORE the construction is trusted on real
data -- applying FX_H1's own lesson. Checks both a winter (EST) and a
summer (EDT) release date convert to the correct, known UTC hour.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd

from fx_h7_nfp_initial_vs_secondary import load_release_instants_utc


def test_release_time_dst_aware():
    releases = load_release_instants_utc()

    # Find a genuine winter release (EST, UTC-5) and a genuine summer release (EDT, UTC-4)
    # from the real loaded calendar, rather than fabricating dates that might not exist in it.
    winter = [r for r in releases if r.month in (1, 2, 12)]
    summer = [r for r in releases if r.month in (6, 7, 8)]
    assert winter, "no winter-month release found in the calendar to test against"
    assert summer, "no summer-month release found in the calendar to test against"

    w = winter[0]
    s = summer[0]
    assert w.hour == 13 and w.minute == 30, f"winter (EST) release should be 13:30 UTC, got {w}"
    assert s.hour == 12 and s.minute == 30, f"summer (EDT) release should be 12:30 UTC, got {s}"
    print(f"PASS: winter release {w.date()} correctly converts to 13:30 UTC (EST, UTC-5).")
    print(f"PASS: summer release {s.date()} correctly converts to 12:30 UTC (EDT, UTC-4).")


if __name__ == "__main__":
    test_release_time_dst_aware()
    print("\nAll FX_H7 NFP-timing regression checks passed.")
