"""FX_H8 -- EUR/USD CPI release: initial reaction vs. secondary response.
See reports/RESEARCH_LEDGER.md for the full pre-registered mechanism
(identical to FX_H7's own, applied to a different event population --
inflation, not employment, information). Discovery-phase screen
(RESEARCH_RULES.md Sec 58), budget-free. Reuses FX_H7's own already-regression
-tested 08:30 America/New_York -> UTC timing conversion verbatim.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from engine.corpus import load_range
from fx_h7_nfp_initial_vs_secondary import load_release_instants_utc, run_block

CALENDAR_PATH = Path(__file__).resolve().parent.parent / "data" / "econ_calendar" / "cpi_release_dates.csv"


def main(start: str, end: str, dev_end: str):
    print(f"Loading EUR/USD {start}..{end}...")
    m1 = load_range("EURUSD", start, end)
    releases = load_release_instants_utc(calendar_path=CALENDAR_PATH)

    run_block(m1, releases, start, dev_end, f"DEVELOPMENT block ({start}..{dev_end})")
    import pandas as pd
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
