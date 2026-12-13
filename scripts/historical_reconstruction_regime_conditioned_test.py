"""Historical Reconstruction -- Regime-Conditioned Test on Genuinely Fresh Years.

Implements `reports/HISTORICAL_RECONSTRUCTION_REGIME_CONDITIONED_PREREGISTRATION.md`
in full, including its own disclosed addendum scoping this down to DXY-only
(the 2015-2018 EUR/USD+GBP/USD+USD/JPY download proved intractable within
this session -- see the addendum for the full disclosure).

Reuses the exact frozen reconstruction methodology from
`historical_reconstruction_replication_by_year.py` (imported, not
duplicated) for 2015-2018, adds a mechanical, pre-specified Fed-funds-rate
regime classification computed from the SAME historical calendar data
already used throughout, and reports the regime split honestly --
including any discrepancy between the pre-registration's own narrative
prediction and what the mechanical rule actually produces.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine.features.significance import block_bootstrap_mean  # noqa: E402
from historical_reconstruction_replication_by_year import (  # noqa: E402
    CALENDAR_PATH, DXY_PATH, OUT_DIR,
    build_evidence_ledger, build_daily_state, forward_returns,
)

FRESH_YEARS = [2015, 2016, 2017, 2018]


def compute_rate_regime(calendar_df: pd.DataFrame, year: int) -> tuple[str, float, float, float]:
    """Mechanical, causal regime classification: trailing 12-month net change
    in the Fed funds rate as of Jan 1 of `year`, using only Fed Interest Rate
    Decision rows dated before each boundary. Returns
    (regime_label, rate_at_year_start, rate_12mo_prior, net_change)."""
    fed = calendar_df[
        (calendar_df["currency"] == "USD")
        & (calendar_df["event"] == "Fed Interest Rate Decision")
        & calendar_df["actual"].notna() & (calendar_df["actual"].str.strip() != "")
    ].copy()
    fed["rate"] = fed["actual"].str.rstrip("%").astype(float)
    fed = fed.sort_values("date_parsed")

    boundary = pd.Timestamp(f"{year}-01-01")
    boundary_prior = pd.Timestamp(f"{year-1}-01-01")

    at_boundary = fed[fed["date_parsed"] < boundary]
    at_prior = fed[fed["date_parsed"] < boundary_prior]
    if at_boundary.empty or at_prior.empty:
        return "insufficient_data", np.nan, np.nan, np.nan

    rate_now = float(at_boundary.iloc[-1]["rate"])
    rate_prior = float(at_prior.iloc[-1]["rate"])
    net_change = rate_now - rate_prior
    regime = "hiking_regime" if net_change > 0 else "easing_or_hold_regime"
    return regime, rate_now, rate_prior, net_change


def run_year_dxy_only(year: int, calendar_df: pd.DataFrame, dxy_full: pd.Series) -> pd.DataFrame:
    evidence = build_evidence_ledger(year, calendar_df)
    evidence.to_csv(OUT_DIR / f"usd_{year}_evidence_ledger.csv", index=False)
    state = build_daily_state(year, evidence)
    state.to_csv(OUT_DIR / f"usd_{year}_daily_state.csv")

    dxy = dxy_full[(dxy_full.index >= f"{year}-01-01") & (dxy_full.index <= f"{year+1}-03-31")]

    horizons = [1, 5, 20]
    results = []
    for h in horizons:
        fwd = forward_returns(dxy.rename("dxy_close"), h)
        fwd_reindexed = fwd.reindex(state.index, method="ffill")
        merged = pd.DataFrame({"label": state["label"], "fwd_ret": fwd_reindexed}).dropna()
        uncond_mean = float(merged["fwd_ret"].mean())
        for label in ["strengthening", "weakening"]:
            sub = merged.loc[merged["label"] == label, "fwd_ret"]
            if len(sub) < 5:
                results.append({
                    "year": year, "target": "dxy_close", "horizon_days": h, "label": label,
                    "n": len(sub), "mean_fwd_ret": np.nan, "uncond_mean": uncond_mean,
                    "excess_vs_uncond": np.nan, "p_value": np.nan, "note": "too few obs",
                })
                continue
            excess = sub.values - uncond_mean
            res = block_bootstrap_mean(list(excess), block_size=max(1, h))
            results.append({
                "year": year, "target": "dxy_close", "horizon_days": h, "label": label,
                "n": len(sub), "mean_fwd_ret": float(sub.mean()), "uncond_mean": uncond_mean,
                "excess_vs_uncond": res.point_estimate, "p_value": res.p_value, "note": "",
            })
    results_df = pd.DataFrame(results)
    results_df.to_csv(OUT_DIR / f"usd_{year}_test_results_dxy_only.csv", index=False)
    return evidence, state, results_df


def main() -> None:
    print("Loading shared inputs (calendar, DXY)...")
    calendar_df = pd.read_csv(CALENDAR_PATH, dtype=str)
    calendar_df["date_parsed"] = pd.to_datetime(calendar_df["date"], format="%d/%m/%Y", errors="coerce")

    dxy = pd.read_csv(DXY_PATH)
    dxy["date"] = pd.to_datetime(dxy["date"], utc=True).dt.tz_localize(None).dt.normalize()
    dxy_full = dxy.set_index("date")["dxy_close"].sort_index()

    print("\n=== Mechanical regime classification (computed before results are seen) ===")
    regimes = {}
    for year in FRESH_YEARS:
        regime, rate_now, rate_prior, net_change = compute_rate_regime(calendar_df, year)
        regimes[year] = regime
        print(f"  {year}: rate@Jan1={rate_now:.2f}%, rate@Jan1(prior yr)={rate_prior:.2f}%, "
              f"net_change={net_change:+.2f}pp -> {regime}")

    all_results = []
    for year in FRESH_YEARS:
        print(f"\n=== Year {year} ({regimes[year]}) ===")
        evidence, state, results_df = run_year_dxy_only(year, calendar_df, dxy_full)
        dim_counts = evidence["dimension"].value_counts().to_dict()
        label_counts = state["label"].value_counts().to_dict()
        print(f"  evidence: {len(evidence)} rows, dims: {dim_counts}")
        print(f"  labels: {label_counts}")
        print(results_df.to_string())
        all_results.append(results_df)

    combined = pd.concat(all_results, ignore_index=True)
    combined["regime"] = combined["year"].map(regimes)
    combined.to_csv(OUT_DIR / "usd_regime_conditioned_fresh_years_summary.csv", index=False)

    print("\n\n=== 20-DAY HORIZON, BY REGIME (the pre-registered comparison) ===")
    d20 = combined[combined["horizon_days"] == 20].dropna(subset=["excess_vs_uncond"])
    for _, r in d20.sort_values(["regime", "year"]).iterrows():
        sign_ok = (r["excess_vs_uncond"] > 0 and r["label"] == "strengthening") or \
                  (r["excess_vs_uncond"] < 0 and r["label"] == "weakening")
        sig = "SIG" if r["p_value"] < 0.05 else ""
        print(f"  {int(r['year'])} ({r['regime']:22s}) {r['label']:14s} "
              f"excess={r['excess_vs_uncond']:+.6f} p={r['p_value']:.3f} "
              f"{'OK' if sign_ok else 'WRONG-SIGN'} {sig}")

    print("\nDone. See", OUT_DIR)


if __name__ == "__main__":
    main()
