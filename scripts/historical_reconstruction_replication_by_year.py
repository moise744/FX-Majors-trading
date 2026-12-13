"""Historical Reconstruction -- Year-by-Year Replication (2019, 2021, 2022, 2024).

Direct follow-up to `historical_reconstruction_usd_2023.py`, per that
report's own §6 "immediate next step": is the 2023 pilot's own 12/12
sign-consistent, partially-significant result a genuine, generalizable
pattern, or does it concentrate in one unusual year -- this program's
own repeatedly, hard-won lesson (v19.30-equivalent placebo-diagnostic
discipline) about single-window results.

The ORIGINAL 2023 script (`historical_reconstruction_usd_2023.py`) is
left entirely untouched/frozen -- this is a separate script that
duplicates its exact methodology, parameterized by year, with NO
changes to any constant, mapping, sign convention, or threshold. 2020
is deliberately excluded from the replication set (COVID-era anomaly,
already disclosed as the reason 2023 was chosen over it in the
original pre-registration).

Outputs, per year:
  reports/historical_reconstruction/usd_<year>_evidence_ledger.csv
  reports/historical_reconstruction/usd_<year>_daily_state.csv
  reports/historical_reconstruction/usd_<year>_test_results.csv
Plus a consolidated cross-year summary:
  reports/historical_reconstruction/usd_replication_by_year_summary.csv
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine.corpus import load_range  # noqa: E402
from engine.features.significance import block_bootstrap_mean  # noqa: E402

CALENDAR_PATH = Path(r"C:\Users\USER\Desktop\MNQ-Futures-trading\data\econ_calendar\Economic_calendar_US.csv")
DXY_PATH = Path(r"C:\Users\USER\Desktop\MNQ-Futures-trading\data\dxy\dxy_daily_full_history.csv")
OUT_DIR = ROOT / "reports" / "historical_reconstruction"
OUT_DIR.mkdir(parents=True, exist_ok=True)

REPLICATION_YEARS = [2019, 2021, 2022, 2024]

# Identical to historical_reconstruction_usd_2023.py -- not changed.
DECAY_HALFLIFE_DAYS = 10
DECAY_FACTOR = 0.5 ** (1.0 / DECAY_HALFLIFE_DAYS)
MIN_PRIOR_OBS_FOR_ZSCORE = 3
WARMUP_DAYS_FOR_THRESHOLD = 20
NEUTRAL_BAND_SD = 0.25

DIMENSION_SUBSTRINGS = {
    "growth": [
        "gdp", "retail sales", "ism", "pmi", "durable goods", "industrial production",
        "capacity utilization", "factory orders", "philadelphia fed", "philly fed",
        "empire state", "chicago pmi", "housing starts", "building permits",
        "existing home sales", "new home sales", "consumer confidence",
        "michigan consumer sentiment",
    ],
    "inflation": [
        "cpi", "ppi", "pce price", "core pce", "import price", "export price",
        "unit labor cost",
    ],
    "labor": [
        "nonfarm payroll", "unemployment rate", "average hourly earnings", "adp",
        "jolts", "initial jobless claims", "continuing jobless claims",
        "challenger job cuts", "labor force participation",
    ],
    "policy_expectation": [
        "fed interest rate decision", "fomc",
    ],
}

INVERTED_SIGN_SUBSTRINGS = [
    "unemployment rate", "initial jobless claims", "continuing jobless claims",
    "challenger job cuts",
]

REFERENCE_PERIOD_SUFFIX = re.compile(r"\s*\((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec|Q[1-4])\.?\s*\d*\)\s*$")


def normalize_event_type(event_name: str) -> str:
    return REFERENCE_PERIOD_SUFFIX.sub("", event_name).strip()


def classify_dimension(event_name: str) -> str | None:
    name = event_name.lower()
    for dim, substrings in DIMENSION_SUBSTRINGS.items():
        for s in substrings:
            if s in name:
                return dim
    return None


def sign_for_event(event_name: str) -> int:
    name = event_name.lower()
    for s in INVERTED_SIGN_SUBSTRINGS:
        if s in name:
            return -1
    return 1


def parse_numeric(raw: str) -> float | None:
    if raw is None:
        return None
    s = raw.strip()
    if s == "":
        return None
    s = s.replace(",", "")
    mult = 1.0
    if s.endswith("%"):
        s = s[:-1]
    elif s.endswith("K"):
        s = s[:-1]
        mult = 1e3
    elif s.endswith("M"):
        s = s[:-1]
        mult = 1e6
    elif s.endswith("B"):
        s = s[:-1]
        mult = 1e9
    try:
        return float(s) * mult
    except ValueError:
        return None


def build_evidence_ledger(year: int, calendar_df: pd.DataFrame) -> pd.DataFrame:
    mask = (
        (calendar_df["currency"] == "USD")
        & (calendar_df["date_parsed"].dt.year == year)
        & (calendar_df["importance"].isin(["medium", "high"]))
        & calendar_df["actual"].notna() & (calendar_df["actual"].str.strip() != "")
        & calendar_df["forecast"].notna() & (calendar_df["forecast"].str.strip() != "")
    )
    sub = calendar_df.loc[mask].copy()
    sub["dimension"] = sub["event"].apply(classify_dimension)
    sub = sub[sub["dimension"].notna()].copy()
    sub["actual_num"] = sub["actual"].apply(parse_numeric)
    sub["forecast_num"] = sub["forecast"].apply(parse_numeric)
    sub = sub[sub["actual_num"].notna() & sub["forecast_num"].notna()].copy()
    sub["raw_surprise"] = sub["actual_num"] - sub["forecast_num"]
    sub["sign"] = sub["event"].apply(sign_for_event)
    sub["signed_surprise"] = sub["raw_surprise"] * sub["sign"]
    sub["event_type"] = sub["event"].apply(normalize_event_type)
    sub = sub.sort_values(["event_type", "date_parsed"]).reset_index(drop=True)

    z_scores = []
    included = []
    history: dict[str, list[float]] = {}
    for _, row in sub.iterrows():
        ev = row["event_type"]
        prior = history.setdefault(ev, [])
        if len(prior) < MIN_PRIOR_OBS_FOR_ZSCORE:
            z_scores.append(np.nan)
            included.append(False)
        else:
            prior_arr = np.array(prior)
            std = prior_arr.std(ddof=1)
            if std == 0 or np.isnan(std):
                z_scores.append(np.nan)
                included.append(False)
            else:
                z = (row["signed_surprise"] - prior_arr.mean()) / std
                z_scores.append(z)
                included.append(True)
        prior.append(row["signed_surprise"])

    sub["z_score"] = z_scores
    sub["scored"] = included
    scored = sub[sub["scored"]].copy()
    scored = scored.sort_values("date_parsed").reset_index(drop=True)
    return scored[["date_parsed", "event", "event_type", "importance", "dimension", "actual", "forecast",
                    "raw_surprise", "sign", "signed_surprise", "z_score"]]


def build_daily_state(year: int, evidence: pd.DataFrame) -> pd.DataFrame:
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
            running = running * DECAY_FACTOR + new_vals[i]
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
        band = NEUTRAL_BAND_SD * trailing_std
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
    combo_aligned = combo.reindex(targets.index, method="ffill")
    targets["combo_log_index"] = combo_aligned
    return targets


def forward_returns(price: pd.Series, horizon_days: int) -> pd.Series:
    log_p = np.log(price) if price.name == "dxy_close" else price
    return log_p.shift(-horizon_days) - log_p


def run_year(year: int, calendar_df: pd.DataFrame, dxy_full: pd.Series) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    evidence = build_evidence_ledger(year, calendar_df)
    evidence.to_csv(OUT_DIR / f"usd_{year}_evidence_ledger.csv", index=False)
    state = build_daily_state(year, evidence)
    state.to_csv(OUT_DIR / f"usd_{year}_daily_state.csv")
    targets = build_target_returns(year, dxy_full)

    horizons = [1, 5, 20]
    results = []
    for target_name in ["dxy_close", "combo_log_index"]:
        price = targets[target_name]
        for h in horizons:
            fwd = forward_returns(price, h)
            fwd_reindexed = fwd.reindex(state.index, method="ffill")
            merged = pd.DataFrame({"label": state["label"], "fwd_ret": fwd_reindexed}).dropna()
            uncond_mean = float(merged["fwd_ret"].mean())
            for label in ["strengthening", "weakening"]:
                sub = merged.loc[merged["label"] == label, "fwd_ret"]
                if len(sub) < 5:
                    results.append({
                        "year": year, "target": target_name, "horizon_days": h, "label": label,
                        "n": len(sub), "mean_fwd_ret": np.nan, "uncond_mean": uncond_mean,
                        "excess_vs_uncond": np.nan, "p_value": np.nan, "note": "too few obs",
                    })
                    continue
                excess = sub.values - uncond_mean
                res = block_bootstrap_mean(list(excess), block_size=max(1, h))
                results.append({
                    "year": year, "target": target_name, "horizon_days": h, "label": label,
                    "n": len(sub), "mean_fwd_ret": float(sub.mean()), "uncond_mean": uncond_mean,
                    "excess_vs_uncond": res.point_estimate, "p_value": res.p_value,
                    "note": "",
                })
    results_df = pd.DataFrame(results)
    results_df.to_csv(OUT_DIR / f"usd_{year}_test_results.csv", index=False)
    return evidence, state, results_df


def main() -> None:
    print("Loading shared inputs (calendar, DXY)...")
    calendar_df = pd.read_csv(CALENDAR_PATH, dtype=str)
    calendar_df["date_parsed"] = pd.to_datetime(calendar_df["date"], format="%d/%m/%Y", errors="coerce")

    dxy = pd.read_csv(DXY_PATH)
    dxy["date"] = pd.to_datetime(dxy["date"], utc=True).dt.tz_localize(None).dt.normalize()
    dxy_full = dxy.set_index("date")["dxy_close"].sort_index()

    all_results = []
    for year in REPLICATION_YEARS:
        print(f"\n=== Year {year} ===")
        evidence, state, results_df = run_year(year, calendar_df, dxy_full)
        dim_counts = evidence["dimension"].value_counts().to_dict()
        label_counts = state["label"].value_counts().to_dict()
        print(f"  evidence: {len(evidence)} rows, dims: {dim_counts}")
        print(f"  labels: {label_counts}")
        print(results_df.to_string())
        all_results.append(results_df)

    combined = pd.concat(all_results, ignore_index=True)
    combined.to_csv(OUT_DIR / "usd_replication_by_year_summary.csv", index=False)

    print("\n\n=== CROSS-YEAR SIGN-CONSISTENCY SUMMARY (2023 pilot + 4 replication years) ===")
    pilot = pd.read_csv(OUT_DIR / "usd_2023_test_results.csv")
    pilot["year"] = 2023
    all_years = pd.concat([pilot, combined], ignore_index=True)
    all_years = all_years.dropna(subset=["excess_vs_uncond"])
    for label in ["strengthening", "weakening"]:
        sub = all_years[all_years["label"] == label]
        n_total = len(sub)
        n_correct_sign = len(sub[(sub["excess_vs_uncond"] > 0) if label == "strengthening" else (sub["excess_vs_uncond"] < 0)])
        n_significant_correct = len(sub[((sub["excess_vs_uncond"] > 0) if label == "strengthening" else (sub["excess_vs_uncond"] < 0)) & (sub["p_value"] < 0.05)])
        print(f"{label}: {n_correct_sign}/{n_total} cells correctly signed, {n_significant_correct}/{n_total} also significant (p<0.05)")

    print("\nDone. See", OUT_DIR)


if __name__ == "__main__":
    main()
