"""Historical Reconstruction -- Parameter-Robustness Sweep.

Implements `reports/HISTORICAL_RECONSTRUCTION_ROBUSTNESS_SWEEP_PREREGISTRATION.md`.
Reuses `build_evidence_ledger` unchanged (evidence scoring does not depend
on the decay/threshold parameters); only the daily-state construction is
re-parameterized, swept across a 3x3 grid (decay half-life x neutral-band
SD) for the 5 already-examined years, both target measures, 20-day
horizon only.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine.corpus import load_range  # noqa: E402
from engine.features.significance import block_bootstrap_mean  # noqa: E402
from historical_reconstruction_replication_by_year import (  # noqa: E402
    CALENDAR_PATH, DXY_PATH, OUT_DIR, DIMENSION_SUBSTRINGS,
    build_evidence_ledger, forward_returns,
)

TEST_YEARS = [2019, 2021, 2022, 2023, 2024]
HALFLIFE_GRID = [5, 10, 20]
THRESHOLD_GRID = [0.15, 0.25, 0.40]
WARMUP_DAYS_FOR_THRESHOLD = 20
HORIZON = 20


def build_daily_state_param(year: int, evidence: pd.DataFrame, halflife: float, threshold_sd: float) -> pd.DataFrame:
    decay_factor = 0.5 ** (1.0 / halflife)
    all_days = pd.date_range(f"{year}-01-01", f"{year}-12-31", freq="B")
    dims = list(DIMENSION_SUBSTRINGS.keys())
    daily_new = {d: pd.Series(0.0, index=all_days) for d in dims}
    for _, row in evidence.iterrows():
        day = pd.Timestamp(row["date_parsed"]).normalize()
        if day not in daily_new[row["dimension"]].index:
            future_days = all_days[all_days >= day]
            if len(future_days) == 0:
                continue
            day = future_days[0]
        daily_new[row["dimension"]][day] += row["z_score"]

    state = pd.DataFrame(index=all_days)
    for d in dims:
        decayed = np.zeros(len(all_days))
        running = 0.0
        new_vals = daily_new[d].values
        for i in range(len(all_days)):
            running = running * decay_factor + new_vals[i]
            decayed[i] = running
        state[f"{d}_score"] = decayed

    state["combined_score"] = state[[f"{d}_score" for d in dims]].sum(axis=1)

    labels = []
    combined = state["combined_score"].values
    for i in range(len(combined)):
        if i < WARMUP_DAYS_FOR_THRESHOLD:
            labels.append("warmup_excluded")
            continue
        trailing_std = combined[: i + 1].std(ddof=1)
        band = threshold_sd * trailing_std
        if combined[i] > band:
            labels.append("strengthening")
        elif combined[i] < -band:
            labels.append("weakening")
        else:
            labels.append("neutral")
    state["label"] = labels
    return state


def build_target_returns(year: int, dxy_full: pd.Series) -> pd.DataFrame:
    dxy = dxy_full[(dxy_full.index >= f"{year}-01-01") & (dxy_full.index <= f"{year+1}-03-31")]
    pairs = {"EURUSD": -1, "GBPUSD": -1, "USDJPY": 1}
    closes = {}
    for sym, sign in pairs.items():
        raw = load_range(sym, f"{year}-01-01", f"{year+1}-03-31")
        daily_close = raw["close"].resample("1D").last().dropna()
        daily_close.index = daily_close.index.tz_localize(None).normalize()
        closes[sym] = np.log(daily_close) * sign
    combo_df = pd.DataFrame(closes).dropna()
    combo = combo_df.mean(axis=1)
    targets = pd.DataFrame(index=dxy.index)
    targets["dxy_close"] = dxy
    targets["combo_log_index"] = combo.reindex(targets.index, method="ffill")
    return targets


def main() -> None:
    print("Loading shared inputs (calendar, DXY)...")
    calendar_df = pd.read_csv(CALENDAR_PATH, dtype=str)
    calendar_df["date_parsed"] = pd.to_datetime(calendar_df["date"], format="%d/%m/%Y", errors="coerce")
    dxy = pd.read_csv(DXY_PATH)
    dxy["date"] = pd.to_datetime(dxy["date"], utc=True).dt.tz_localize(None).dt.normalize()
    dxy_full = dxy.set_index("date")["dxy_close"].sort_index()

    print("Building evidence ledgers (unchanged across the grid) and target returns per year...")
    evidence_by_year = {}
    targets_by_year = {}
    for year in TEST_YEARS:
        evidence_by_year[year] = build_evidence_ledger(year, calendar_df)
        targets_by_year[year] = build_target_returns(year, dxy_full)

    results = []
    for halflife in HALFLIFE_GRID:
        for threshold in THRESHOLD_GRID:
            for year in TEST_YEARS:
                evidence = evidence_by_year[year]
                state = build_daily_state_param(year, evidence, halflife, threshold)
                targets = targets_by_year[year]
                for target_name in ["dxy_close", "combo_log_index"]:
                    price = targets[target_name]
                    fwd = forward_returns(price, HORIZON)
                    fwd_reindexed = fwd.reindex(state.index, method="ffill")
                    merged = pd.DataFrame({"label": state["label"], "fwd_ret": fwd_reindexed}).dropna()
                    uncond_mean = float(merged["fwd_ret"].mean())
                    for label in ["strengthening", "weakening"]:
                        sub = merged.loc[merged["label"] == label, "fwd_ret"]
                        if len(sub) < 5:
                            results.append({
                                "halflife": halflife, "threshold_sd": threshold, "year": year,
                                "target": target_name, "label": label, "n": len(sub),
                                "excess_vs_uncond": np.nan, "p_value": np.nan, "note": "too few obs",
                            })
                            continue
                        excess = sub.values - uncond_mean
                        res = block_bootstrap_mean(list(excess), block_size=HORIZON)
                        results.append({
                            "halflife": halflife, "threshold_sd": threshold, "year": year,
                            "target": target_name, "label": label, "n": len(sub),
                            "excess_vs_uncond": res.point_estimate, "p_value": res.p_value, "note": "",
                        })
            print(f"  done: halflife={halflife}, threshold={threshold}")

    results_df = pd.DataFrame(results)
    results_df.to_csv(OUT_DIR / "usd_robustness_sweep_results.csv", index=False)

    print("\n=== Sign-consistency summary, by (halflife, threshold) cell, across 5 years x 2 targets x 2 labels (20 cells/grid-point) ===")
    valid = results_df.dropna(subset=["excess_vs_uncond"])
    summary_rows = []
    for halflife in HALFLIFE_GRID:
        for threshold in THRESHOLD_GRID:
            cell = valid[(valid["halflife"] == halflife) & (valid["threshold_sd"] == threshold)]
            n_correct = 0
            n_total = 0
            for _, r in cell.iterrows():
                n_total += 1
                if (r["label"] == "strengthening" and r["excess_vs_uncond"] > 0) or \
                   (r["label"] == "weakening" and r["excess_vs_uncond"] < 0):
                    n_correct += 1
            n_sig_correct = len(cell[(cell["p_value"] < 0.05) & (
                ((cell["label"] == "strengthening") & (cell["excess_vs_uncond"] > 0)) |
                ((cell["label"] == "weakening") & (cell["excess_vs_uncond"] < 0))
            )])
            marker = " <- ORIGINAL" if (halflife == 10 and threshold == 0.25) else ""
            print(f"  halflife={halflife:2d}, threshold={threshold:.2f}: {n_correct}/{n_total} correctly signed, "
                  f"{n_sig_correct}/{n_total} also significant{marker}")
            summary_rows.append({"halflife": halflife, "threshold_sd": threshold,
                                  "n_correct": n_correct, "n_total": n_total, "n_sig_correct": n_sig_correct})
    pd.DataFrame(summary_rows).to_csv(OUT_DIR / "usd_robustness_sweep_summary.csv", index=False)
    print("\nDone. See", OUT_DIR)


if __name__ == "__main__":
    main()
