"""Historical Reconstruction -- Diagnostic Dimension/Event-Type Decomposition.

Implements `reports/HISTORICAL_RECONSTRUCTION_DIAGNOSTIC_DECOMPOSITION_PREREGISTRATION.md`.

PURE DIAGNOSTIC WORK: every z-score used here was already computed and
saved to disk by the earlier reconstruction/replication scripts
(`usd_<year>_evidence_ledger.csv`). This script does not re-score any
evidence -- it only re-aggregates the ALREADY-COMPUTED numbers into
finer groupings (single dimension, event-type sub-family, state level
vs. state change) using the identical frozen decay half-life (10 days)
and neutral-band threshold (+-0.25 SD). No parameter is retuned. No
new weighting is introduced.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine.features.significance import block_bootstrap_mean  # noqa: E402
from historical_reconstruction_replication_by_year import DXY_PATH, OUT_DIR, forward_returns  # noqa: E402

TEST_YEARS = [2019, 2021, 2022, 2023, 2024]
DECAY_HALFLIFE_DAYS = 10
DECAY_FACTOR = 0.5 ** (1.0 / DECAY_HALFLIFE_DAYS)
WARMUP_DAYS_FOR_THRESHOLD = 20
NEUTRAL_BAND_SD = 0.25
HORIZON = 20

# Fixed, pre-specified sub-families within each already-existing dimension --
# defined by exact event_type match against the already-observed inventory,
# before any decomposition result is seen.
SUBFAMILIES = {
    "inflation": {
        "cpi": ["CPI (MoM)", "CPI (YoY)", "Core CPI (MoM)", "Core CPI (YoY)"],
        "ppi": ["PPI (MoM)", "Core PPI (MoM)"],
        "pce": ["Core PCE Price Index (MoM)", "Core PCE Price Index (YoY)", "Core PCE Prices",
                "PCE Price index (YoY)", "PCE price index (MoM)"],
        "trade_prices": ["Import Price Index (MoM)", "Export Price Index (MoM)"],
        "labor_cost": ["Unit Labor Costs (QoQ)"],
    },
    "labor": {
        "payrolls": ["Nonfarm Payrolls", "Private Nonfarm Payrolls", "ADP Nonfarm Employment Change"],
        "unemployment": ["Unemployment Rate", "U6 Unemployment Rate"],
        "claims": ["Initial Jobless Claims", "Continuing Jobless Claims"],
        "wages": ["Average Hourly Earnings (MoM)", "Average Hourly Earnings (YoY) (YoY)"],
        "other_labor": ["JOLTS Job Openings"],
    },
    "growth": {
        "retail": ["Retail Sales (MoM)", "Core Retail Sales (MoM)"],
        "gdp": ["GDP (QoQ)", "GDP Price Index (QoQ)", "Atlanta Fed GDPNow"],
        "ism_pmi": ["ISM Manufacturing PMI", "ISM Manufacturing Employment", "ISM Manufacturing Prices",
                    "ISM Non-Manufacturing PMI", "ISM Non-Manufacturing Employment", "ISM Non-Manufacturing Prices",
                    "Chicago PMI", "Philadelphia Fed Manufacturing Index", "Philly Fed Employment",
                    "NY Empire State Manufacturing Index"],
        "housing": ["Housing Starts", "Housing Starts (MoM)", "Building Permits", "Existing Home Sales",
                    "Existing Home Sales (MoM)", "New Home Sales", "New Home Sales (MoM)"],
        "industrial_factory": ["Industrial Production (MoM)", "Industrial Production (YoY)",
                                "Factory Orders (MoM)", "Durable Goods Orders (MoM)", "Core Durable Goods Orders (MoM)"],
        "sentiment": ["CB Consumer Confidence", "Michigan Consumer Sentiment"],
    },
}


def build_group_state(year: int, evidence: pd.DataFrame, event_types: list[str] | None,
                       dimension_filter: str | None) -> pd.DataFrame:
    """Builds a decayed daily state (identical decay/threshold to the frozen
    reconstruction) from a SUBSET of the already-computed z-scores -- either
    all rows in one dimension (dimension_filter set, event_types=None) or a
    specific list of event_type names (a sub-family within a dimension)."""
    all_days = pd.date_range(f"{year}-01-01", f"{year}-12-31", freq="B")
    if event_types is not None:
        sub = evidence[evidence["event_type"].isin(event_types)]
    else:
        sub = evidence[evidence["dimension"] == dimension_filter]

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
    state["score"] = decayed
    state["n_events"] = len(sub)

    level_labels = []
    change_labels = []
    diffs = np.diff(decayed, prepend=decayed[0])
    for i in range(len(decayed)):
        if i < WARMUP_DAYS_FOR_THRESHOLD:
            level_labels.append("warmup_excluded")
            change_labels.append("warmup_excluded")
            continue
        trailing_std = decayed[: i + 1].std(ddof=1)
        band = NEUTRAL_BAND_SD * trailing_std
        if decayed[i] > band:
            level_labels.append("strengthening")
        elif decayed[i] < -band:
            level_labels.append("weakening")
        else:
            level_labels.append("neutral")

        diff_trailing_std = diffs[: i + 1].std(ddof=1)
        diff_band = NEUTRAL_BAND_SD * diff_trailing_std if diff_trailing_std > 0 else 0.0
        if diffs[i] > diff_band:
            change_labels.append("strengthening")
        elif diffs[i] < -diff_band:
            change_labels.append("weakening")
        else:
            change_labels.append("neutral")

    state["label_level"] = level_labels
    state["label_change"] = change_labels
    return state


def test_group(year: int, state: pd.DataFrame, dxy_full: pd.Series, label_col: str) -> list[dict]:
    dxy = dxy_full[(dxy_full.index >= f"{year}-01-01") & (dxy_full.index <= f"{year+1}-03-31")]
    fwd = forward_returns(dxy.rename("dxy_close"), HORIZON)
    fwd_reindexed = fwd.reindex(state.index, method="ffill")
    merged = pd.DataFrame({"label": state[label_col], "fwd_ret": fwd_reindexed}).dropna()
    uncond_mean = float(merged["fwd_ret"].mean())
    results = []
    for label in ["strengthening", "weakening"]:
        sub = merged.loc[merged["label"] == label, "fwd_ret"]
        if len(sub) < 5:
            results.append({"label": label, "n": len(sub), "excess_vs_uncond": np.nan, "p_value": np.nan})
            continue
        excess = sub.values - uncond_mean
        res = block_bootstrap_mean(list(excess), block_size=HORIZON)
        results.append({"label": label, "n": len(sub), "excess_vs_uncond": res.point_estimate, "p_value": res.p_value})
    return results


def sign_ok(label: str, excess: float) -> bool:
    return (label == "strengthening" and excess > 0) or (label == "weakening" and excess < 0)


def main() -> None:
    dxy = pd.read_csv(DXY_PATH)
    dxy["date"] = pd.to_datetime(dxy["date"], utc=True).dt.tz_localize(None).dt.normalize()
    dxy_full = dxy.set_index("date")["dxy_close"].sort_index()

    evidence_by_year = {}
    for year in TEST_YEARS:
        evidence_by_year[year] = pd.read_csv(OUT_DIR / f"usd_{year}_evidence_ledger.csv", parse_dates=["date_parsed"])

    # === Part 1: dimension-level decomposition (state LEVEL) ===
    print("=== PART 1: Dimension-level decomposition (state LEVEL), 20-day horizon, DXY ===\n")
    dim_rows = []
    for dim in ["growth", "inflation", "labor"]:
        for year in TEST_YEARS:
            state = build_group_state(year, evidence_by_year[year], None, dim)
            for r in test_group(year, state, dxy_full, "label_level"):
                dim_rows.append({"dimension": dim, "year": year, **r})
    dim_df = pd.DataFrame(dim_rows)
    dim_df.to_csv(OUT_DIR / "usd_diagnostic_dimension_level.csv", index=False)

    print(f"{'Dimension':<10} " + " ".join(f"{y:>18}" for y in TEST_YEARS))
    for dim in ["growth", "inflation", "labor"]:
        line = f"{dim:<10} "
        for year in TEST_YEARS:
            cell = dim_df[(dim_df["dimension"] == dim) & (dim_df["year"] == year)]
            marks = []
            for _, r in cell.iterrows():
                if pd.isna(r["excess_vs_uncond"]):
                    marks.append("n/a")
                    continue
                ok = sign_ok(r["label"], r["excess_vs_uncond"])
                sig = r["p_value"] < 0.05
                marks.append(("+" if ok else "-") + ("!" if (ok and sig) else ""))
            line += f"{'/'.join(marks):>18} "
        print(line)
    print(f"{'policy':<10} " + " ".join(f"{'missing':>18}" for _ in TEST_YEARS))
    print(f"{'risk':<10} " + " ".join(f"{'missing':>18}" for _ in TEST_YEARS))
    print(f"{'commodity':<10} " + " ".join(f"{'missing':>18}" for _ in TEST_YEARS))
    print("\n(format per cell: strengthening/weakening; + = correctly signed, - = wrong signed, ! = also p<0.05)\n")

    # === Part 2: event-type sub-family decomposition ===
    print("\n=== PART 2: Event-type sub-family decomposition (state LEVEL), 20-day horizon, DXY ===\n")
    sub_rows = []
    for dim, families in SUBFAMILIES.items():
        for fam_name, event_types in families.items():
            for year in TEST_YEARS:
                state = build_group_state(year, evidence_by_year[year], event_types, None)
                n_events = state["n_events"].iloc[0]
                for r in test_group(year, state, dxy_full, "label_level"):
                    sub_rows.append({"dimension": dim, "subfamily": fam_name, "year": year,
                                      "n_events_in_year": n_events, **r})
    sub_df = pd.DataFrame(sub_rows)
    sub_df.to_csv(OUT_DIR / "usd_diagnostic_subfamily_level.csv", index=False)

    for dim, families in SUBFAMILIES.items():
        print(f"--- {dim} ---")
        print(f"{'Subfamily':<20} " + " ".join(f"{y:>18}" for y in TEST_YEARS))
        for fam_name in families:
            line = f"{fam_name:<20} "
            for year in TEST_YEARS:
                cell = sub_df[(sub_df["dimension"] == dim) & (sub_df["subfamily"] == fam_name) & (sub_df["year"] == year)]
                marks = []
                for _, r in cell.iterrows():
                    if pd.isna(r["excess_vs_uncond"]):
                        marks.append("n/a")
                        continue
                    ok = sign_ok(r["label"], r["excess_vs_uncond"])
                    sig = r["p_value"] < 0.05
                    marks.append(("+" if ok else "-") + ("!" if (ok and sig) else ""))
                line += f"{'/'.join(marks):>18} "
            print(line)
        print()

    # === Part 3: state level vs. state change (combined 3-dimension score, matching the original frozen construction) ===
    print("\n=== PART 3: State LEVEL vs. state CHANGE, combined growth+inflation+labor score, 20-day horizon, DXY ===\n")
    change_rows = []
    for year in TEST_YEARS:
        ev = evidence_by_year[year]
        # combined = sum of the 3 dimension-only states, matching the original combined_score construction exactly
        all_days = pd.date_range(f"{year}-01-01", f"{year}-12-31", freq="B")
        combined_decayed = np.zeros(len(all_days))
        for dim in ["growth", "inflation", "labor"]:
            st = build_group_state(year, ev, None, dim)
            combined_decayed += st["score"].values
        state = pd.DataFrame(index=all_days)
        state["score"] = combined_decayed
        diffs = np.diff(combined_decayed, prepend=combined_decayed[0])
        level_labels, change_labels = [], []
        for i in range(len(combined_decayed)):
            if i < WARMUP_DAYS_FOR_THRESHOLD:
                level_labels.append("warmup_excluded")
                change_labels.append("warmup_excluded")
                continue
            trailing_std = combined_decayed[: i + 1].std(ddof=1)
            band = NEUTRAL_BAND_SD * trailing_std
            level_labels.append("strengthening" if combined_decayed[i] > band else ("weakening" if combined_decayed[i] < -band else "neutral"))
            diff_std = diffs[: i + 1].std(ddof=1)
            diff_band = NEUTRAL_BAND_SD * diff_std if diff_std > 0 else 0.0
            change_labels.append("strengthening" if diffs[i] > diff_band else ("weakening" if diffs[i] < -diff_band else "neutral"))
        state["label_level"] = level_labels
        state["label_change"] = change_labels

        for variant, col in [("level", "label_level"), ("change", "label_change")]:
            for r in test_group(year, state, dxy_full, col):
                change_rows.append({"variant": variant, "year": year, **r})
    change_df = pd.DataFrame(change_rows)
    change_df.to_csv(OUT_DIR / "usd_diagnostic_level_vs_change.csv", index=False)

    for variant in ["level", "change"]:
        print(f"--- {variant} ---")
        for year in TEST_YEARS:
            cell = change_df[(change_df["variant"] == variant) & (change_df["year"] == year)]
            for _, r in cell.iterrows():
                if pd.isna(r["excess_vs_uncond"]):
                    continue
                ok = sign_ok(r["label"], r["excess_vs_uncond"])
                sig = r["p_value"] < 0.05
                print(f"  {year} {r['label']:14s} excess={r['excess_vs_uncond']:+.6f} p={r['p_value']:.3f} "
                      f"{'OK' if ok else 'WRONG-SIGN'}{' SIG' if (ok and sig) else ''}")
        print()

    print("Done. See", OUT_DIR)


if __name__ == "__main__":
    main()
