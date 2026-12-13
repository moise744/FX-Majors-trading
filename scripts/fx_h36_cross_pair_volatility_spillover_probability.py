"""FX_H36 -- does an extreme daily realized-range day in ONE major USD
pair predict an elevated realized range the FOLLOWING trading day in the
OTHER major USD pair (EUR/USD -> GBP/USD, and the mirror GBP/USD ->
EUR/USD)?

Genuinely fresh, cross-pair mechanism -- RESEARCH_RULES.md Sec 10/Sec 21's own
"currency-factor thinking" and "cross-asset confirmation" families,
applied here across two related USD pairs rather than an external asset
class. Distinct from FX_H17 (which tested each pair's own SELF range
-persistence, both MARGINAL) and from FX_H19 (EUR/USD vs. GBP/USD daily
DIRECTIONAL/relative-performance divergence, decisively NULL) -- this is
a Question A (magnitude) spillover test, using the pairs' own respective
RANGES, not their signed returns or relative performance. Requires no
new download or external data source -- reuses FX_H17's own already
-boundary-verified `build_daily()` function verbatim on both pairs' own
already-downloaded corpora, so no new date/session-boundary arithmetic
is introduced and no new synthetic boundary test is required for this
specific screen.

Mechanism, both tested equally (Sec 45, name the loser; Sec 101, Question
A only -- no directional claim): SHARED-USD-LIQUIDITY-REGIME (a
volatility spike in one major USD pair plausibly reflects a broad,
cross-pair liquidity/volatility-regime shift -- a risk-off shock, thin
holiday liquidity, a major unscheduled macro surprise, a broad-dollar
repricing episode -- that persists at least one more trading day and
should therefore also elevate the OTHER pair's own forward range, since
both pairs share the same USD leg and often the same participant base)
vs. IDIOSYNCRATIC/PAIR-SPECIFIC (the volatility spike reflects EUR- or
GBP-specific news with no genuine cross-pair information content, in
which case no spillover should be detectable).

Primary output: mean forward-day range in the OTHER pair, compared
between the source pair's own HIGH-range and LOW-range terciles (causal,
trailing-20-day z-score, per FX_H17's own established convention) via a
block-bootstrap difference-of-means test. Development 2019-2022,
validation 2023-2025. Question A (magnitude) only -- makes no directional
claim, per Sec 76/Sec 101.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd

from engine.corpus import load_range
from engine.features.significance import block_bootstrap_difference
from fx_h17_daily_range_persistence_probability import build_daily

DEV_START, DEV_END = "2019-01-01", "2022-12-31"
VAL_START, VAL_END = "2023-01-01", "2025-12-31"
BLOCK_SIZE = 5


def run_block(source: pd.DataFrame, target: pd.DataFrame, start: str, end: str,
              source_name: str, target_name: str, label: str):
    print(f"\n{'=' * 90}\n{label}\n{'=' * 90}")
    common = source.index.intersection(target.index)
    src = source.loc[common]
    tgt = target.loc[common]
    src = src[(src.index >= pd.Timestamp(start)) & (src.index <= pd.Timestamp(end))]
    tgt = tgt.loc[src.index]
    if len(src) < 45:
        print("  too few obs, skipping")
        return

    lo = src["range_z"].quantile(1 / 3)
    hi = src["range_z"].quantile(2 / 3)
    low_dates = src[src["range_z"] <= lo].index
    high_dates = src[src["range_z"] >= hi].index

    high_fwd = tgt.loc[high_dates, "fwd_range"].dropna()
    low_fwd = tgt.loc[low_dates, "fwd_range"].dropna()
    res = block_bootstrap_difference(
        high_fwd.tolist(), low_fwd.tolist(),
        block_size_a=BLOCK_SIZE, block_size_b=BLOCK_SIZE, n_bootstrap=3000, seed=0,
    )
    sig = "SIGNIFICANT" if res.p_value < 0.05 else "not significant"
    print(f"  {source_name} HIGH-range day -> {target_name}'s own NEXT day range: "
          f"n HIGH={len(high_fwd):,}, n LOW={len(low_fwd):,}")
    print(f"  mean {target_name} fwd range | {source_name}=HIGH: {high_fwd.mean():.6f}, "
          f"| {source_name}=LOW: {low_fwd.mean():.6f}")
    print(f"  diff (HIGH-LOW)={res.point_estimate:+.6f}, p={res.p_value:.4f} [{sig}] "
          f"(positive diff = spillover/shared-regime, ~zero = idiosyncratic)")


def main():
    print("Loading EURUSD and GBPUSD 1-minute corpora (2019-2025)...")
    eur_m1 = load_range("EURUSD", "2019-01-01", "2025-12-31")
    gbp_m1 = load_range("GBPUSD", "2019-01-01", "2025-12-31")
    eur_daily = build_daily(eur_m1)
    gbp_daily = build_daily(gbp_m1)
    print(f"EUR/USD usable days: {len(eur_daily):,}, GBP/USD usable days: {len(gbp_daily):,}")

    for src, tgt, sname, tname in [(eur_daily, gbp_daily, "EUR/USD", "GBP/USD"),
                                    (gbp_daily, eur_daily, "GBP/USD", "EUR/USD")]:
        run_block(src, tgt, DEV_START, DEV_END, sname, tname,
                  f"DEVELOPMENT block ({DEV_START}..{DEV_END}) -- {sname} -> {tname}")
        run_block(src, tgt, VAL_START, VAL_END, sname, tname,
                  f"VALIDATION block ({VAL_START}..{VAL_END}) -- {sname} -> {tname}")

    print(f"\n{'=' * 90}\nDiscovery-phase conclusion (not a formal hypothesis; no variant budget consumed)")
    print("=" * 90)


if __name__ == "__main__":
    main()
