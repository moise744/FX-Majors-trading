"""Historical Reconstruction -- Frozen Labor-Level USD Holdout Test.

Implements `reports/HISTORICAL_RECONSTRUCTION_LABOR_LEVEL_HOLDOUT_PREREGISTRATION.md`
in full. Tests the labor dimension alone (LEVEL construction, identical
frozen parameters) against the original full combined state, on 2015-2018
-- years never used to discover the labor/level finding.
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

HOLDOUT_YEARS = [2015, 2016, 2017, 2018]
DECAY_HALFLIFE_DAYS = 10
DECAY_FACTOR = 0.5 ** (1.0 / DECAY_HALFLIFE_DAYS)
WARMUP_DAYS_FOR_THRESHOLD = 20
NEUTRAL_BAND_SD = 0.25
HORIZONS = [1, 5, 20]


def build_group_level_state(year: int, evidence: pd.DataFrame, dims: list[str]) -> pd.DataFrame:
    all_days = pd.date_range(f"{year}-01-01", f"{year}-12-31", freq="B")
    sub = evidence[evidence["dimension"].isin(dims)]
    daily_new = pd.Series(0.0, index=all_days)
    for _, row in sub.iterrows():
        day = pd.Timestamp(row["date_parsed"]).normalize()
        if day not in daily_new.index:
            future_days = all_days[all_days >= day]
            if len(future_days) == 0:
                continue
            day = future_days[0]
        daily_new[day] += row["z_score"]

    decayed = np.zeros(len(all_days))
    running = 0.0
    new_vals = daily_new.values
    for i in range(len(all_days)):
        running = running * DECAY_FACTOR + new_vals[i]
        decayed[i] = running

    state = pd.DataFrame(index=all_days)
    labels = []
    for i in range(len(decayed)):
        if i < WARMUP_DAYS_FOR_THRESHOLD:
            labels.append("warmup_excluded")
            continue
        trailing_std = decayed[: i + 1].std(ddof=1)
        band = NEUTRAL_BAND_SD * trailing_std
        labels.append("strengthening" if decayed[i] > band else ("weakening" if decayed[i] < -band else "neutral"))
    state["label"] = labels
    return state


def build_target_returns(year: int, dxy_full: pd.Series, need_combo: bool) -> pd.DataFrame:
    dxy = dxy_full[(dxy_full.index >= f"{year}-01-01") & (dxy_full.index <= f"{year+1}-03-31")]
    targets = pd.DataFrame(index=dxy.index)
    targets["dxy_close"] = dxy

    if need_combo:
        pairs = {"EURUSD": -1, "GBPUSD": -1, "USDJPY": 1}
        closes = {}
        missing = []
        for sym, sign in pairs.items():
            try:
                raw = load_range(sym, f"{year}-01-01", f"{year+1}-03-31")
            except FileNotFoundError:
                missing.append(sym)
                continue
            daily_close = raw["close"].resample("1D").last().dropna()
            daily_close.index = daily_close.index.tz_localize(None).normalize()
            closes[sym] = np.log(daily_close) * sign
        if missing:
            print(f"    [year {year}] combo target UNAVAILABLE, missing: {missing} -- DXY-only for this year")
            targets["combo_log_index"] = np.nan
        else:
            combo_df = pd.DataFrame(closes).dropna()
            combo = combo_df.mean(axis=1)
            targets["combo_log_index"] = combo.reindex(targets.index, method="ffill")
    else:
        targets["combo_log_index"] = np.nan
    return targets


def test_state(year: int, state: pd.DataFrame, targets: pd.DataFrame) -> list[dict]:
    results = []
    for target_name in ["dxy_close", "combo_log_index"]:
        price = targets[target_name]
        if price.isna().all():
            continue
        for h in HORIZONS:
            fwd = forward_returns(price.rename(target_name), h)
            fwd_reindexed = fwd.reindex(state.index, method="ffill")
            merged = pd.DataFrame({"label": state["label"], "fwd_ret": fwd_reindexed}).dropna()
            uncond_mean = float(merged["fwd_ret"].mean())
            for label in ["strengthening", "weakening"]:
                sub = merged.loc[merged["label"] == label, "fwd_ret"]
                if len(sub) < 5:
                    results.append({"year": year, "target": target_name, "horizon_days": h, "label": label,
                                     "n": len(sub), "excess_vs_uncond": np.nan, "p_value": np.nan, "note": "too few obs"})
                    continue
                excess = sub.values - uncond_mean
                res = block_bootstrap_mean(list(excess), block_size=max(1, h))
                results.append({"year": year, "target": target_name, "horizon_days": h, "label": label,
                                 "n": len(sub), "excess_vs_uncond": res.point_estimate, "p_value": res.p_value, "note": ""})
    return results


def main() -> None:
    print("Loading shared inputs...")
    calendar_df = pd.read_csv(CALENDAR_PATH, dtype=str)
    calendar_df["date_parsed"] = pd.to_datetime(calendar_df["date"], format="%d/%m/%Y", errors="coerce")
    dxy = pd.read_csv(DXY_PATH)
    dxy["date"] = pd.to_datetime(dxy["date"], utc=True).dt.tz_localize(None).dt.normalize()
    dxy_full = dxy.set_index("date")["dxy_close"].sort_index()

    all_results = []
    for year in HOLDOUT_YEARS:
        print(f"\n=== Year {year} ===")
        evidence = build_evidence_ledger(year, calendar_df)
        evidence.to_csv(OUT_DIR / f"usd_{year}_evidence_ledger.csv", index=False)

        need_combo = True  # attempt; falls back to DXY-only per-year if data missing
        targets = build_target_returns(year, dxy_full, need_combo)

        labor_state = build_group_level_state(year, evidence, ["labor"])
        full_state = build_group_level_state(year, evidence, ["growth", "inflation", "labor"])

        labor_results = test_state(year, labor_state, targets)
        for r in labor_results:
            r["construction"] = "labor_only"
        full_results = test_state(year, full_state, targets)
        for r in full_results:
            r["construction"] = "full_combined"

        all_results.extend(labor_results)
        all_results.extend(full_results)

        print(f"  labor_only labels: {labor_state['label'].value_counts().to_dict()}")
        print(f"  full_combined labels: {full_state['label'].value_counts().to_dict()}")

    results_df = pd.DataFrame(all_results)
    results_df.to_csv(OUT_DIR / "usd_labor_level_holdout_results.csv", index=False)

    print("\n\n=== SUMMARY: labor_only vs full_combined, by year, 20-day horizon ===")
    d20 = results_df[results_df["horizon_days"] == 20].dropna(subset=["excess_vs_uncond"])
    for construction in ["labor_only", "full_combined"]:
        print(f"\n--- {construction} ---")
        for _, r in d20[d20["construction"] == construction].sort_values(["year", "target", "label"]).iterrows():
            ok = (r["label"] == "strengthening" and r["excess_vs_uncond"] > 0) or \
                 (r["label"] == "weakening" and r["excess_vs_uncond"] < 0)
            sig = "SIG" if r["p_value"] < 0.05 else ""
            print(f"  {int(r['year'])} {r['target']:16s} {r['label']:14s} excess={r['excess_vs_uncond']:+.6f} "
                  f"p={r['p_value']:.3f} {'OK' if ok else 'WRONG-SIGN'} {sig}")

    print("\nDone. See", OUT_DIR)


if __name__ == "__main__":
    main()
