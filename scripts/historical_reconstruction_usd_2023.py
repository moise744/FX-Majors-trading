"""Historical Reconstruction -- USD, Calendar Year 2023.

Implements the methodology pre-registered in
`reports/HISTORICAL_RECONSTRUCTION_USD_2023_PREREGISTRATION.md` in full,
before any result is seen. RESEARCH_RULES.md Sec 0.6.42 / Sec 0.6.43.

Builds a genuine, causal, day-by-day USD macro-state trajectory for
2023 from the historical econ-calendar's own real actual/forecast
values (no web search, no hindsight -- these are literal historical
vintage records), then tests whether that state beats a naive
"no view" baseline (Sec 0.6.21) at predicting forward USD-direction
returns, via block-bootstrap significance (engine/features/significance.py).

Outputs:
  reports/historical_reconstruction/usd_2023_evidence_ledger.csv
  reports/historical_reconstruction/usd_2023_daily_state.csv
  reports/historical_reconstruction/USD_2023_RECONSTRUCTION_RESULTS.md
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

YEAR = 2023
DECAY_HALFLIFE_DAYS = 10
DECAY_FACTOR = 0.5 ** (1.0 / DECAY_HALFLIFE_DAYS)
MIN_PRIOR_OBS_FOR_ZSCORE = 3  # need >=3 strictly-prior surprises of the same event type before scoring
WARMUP_DAYS_FOR_THRESHOLD = 20  # trading days before the neutral-band threshold is computed causally
NEUTRAL_BAND_SD = 0.25

# Sec 3 of the pre-registration -- fixed before any result is seen.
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

# Event types where a LOWER actual (vs forecast) is the positive/strengthening surprise.
INVERTED_SIGN_SUBSTRINGS = [
    "unemployment rate", "initial jobless claims", "continuing jobless claims",
    "challenger job cuts",
]


REFERENCE_PERIOD_SUFFIX = re.compile(r"\s*\((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec|Q[1-4])\.?\s*\d*\)\s*$")


def normalize_event_type(event_name: str) -> str:
    """Strips a trailing reference-period marker like ' (Dec)' or ' (Q4)' so the
    same recurring release (e.g. 'CPI (MoM)') is recognized as one event TYPE
    across months, not a new type every month -- a real bug caught before
    trusting any result: without this, most event types occur only once a
    year and never accumulate the >=3 prior observations z-scoring requires."""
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
    """Parses values like '0.3%', '223K', '-0.31%', '300.97', '5,517K' into a float.
    Returns None if unparseable (excluded, never guessed)."""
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


def build_evidence_ledger() -> pd.DataFrame:
    df = pd.read_csv(CALENDAR_PATH, dtype=str)
    df["date_parsed"] = pd.to_datetime(df["date"], format="%d/%m/%Y", errors="coerce")
    mask = (
        (df["currency"] == "USD")
        & (df["date_parsed"].dt.year == YEAR)
        & (df["importance"].isin(["medium", "high"]))
        & df["actual"].notna() & (df["actual"].str.strip() != "")
        & df["forecast"].notna() & (df["forecast"].str.strip() != "")
    )
    sub = df.loc[mask].copy()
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

    # Causal z-score per event TYPE (reference-period suffix stripped, see
    # normalize_event_type): standardize against strictly-prior surprises of the
    # same recurring release only, expanding window, no lookahead.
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


def build_daily_state(evidence: pd.DataFrame) -> pd.DataFrame:
    all_days = pd.date_range(f"{YEAR}-01-01", f"{YEAR}-12-31", freq="B")  # business days, USD calendar proxy
    dims = list(DIMENSION_SUBSTRINGS.keys())
    daily_new = {d: pd.Series(0.0, index=all_days) for d in dims}
    for _, row in evidence.iterrows():
        day = pd.Timestamp(row["date_parsed"]).normalize()
        if day not in daily_new[row["dimension"]].index:
            # release fell on a non-business day per this proxy calendar (rare) -- roll to next business day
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

    # Causal, expanding-window threshold for the neutral band -- never uses future data.
    labels = []
    combined = state["combined_score"].values
    for i in range(len(combined)):
        if i < WARMUP_DAYS_FOR_THRESHOLD:
            labels.append("warmup_excluded")
            continue
        trailing_std = combined[: i + 1].std(ddof=1)  # expanding, includes today, still causal (today's value already known today)
        band = NEUTRAL_BAND_SD * trailing_std
        if combined[i] > band:
            labels.append("strengthening")
        elif combined[i] < -band:
            labels.append("weakening")
        else:
            labels.append("neutral")
    state["label"] = labels
    return state


def build_target_returns() -> pd.DataFrame:
    dxy = pd.read_csv(DXY_PATH)
    # The raw 'date' column mixes tz offsets across DST transitions (e.g. -05:00 vs -04:00),
    # which pd.to_datetime rejects without utc=True -- parse to UTC first, then drop tz info,
    # a real bug caught before trusting any result.
    dxy["date"] = pd.to_datetime(dxy["date"], utc=True).dt.tz_localize(None).dt.normalize()
    dxy = dxy.set_index("date")["dxy_close"].sort_index()
    dxy = dxy[(dxy.index >= f"{YEAR}-01-01") & (dxy.index <= f"{YEAR+1}-03-31")]

    pairs = {"EURUSD": -1, "GBPUSD": -1, "USDJPY": 1}
    closes = {}
    for sym, sign in pairs.items():
        raw = load_range(sym, f"{YEAR}-01-01", f"{YEAR+1}-03-31")  # already indexed by timestamp
        daily_close = raw["close"].resample("1D").last().dropna()
        daily_close.index = daily_close.index.tz_localize(None).normalize()
        closes[sym] = np.log(daily_close) * sign  # sign-adjusted log price, so a rise = USD strength

    combo_df = pd.DataFrame(closes).dropna()
    combo = combo_df.mean(axis=1)  # equal-weighted combination of sign-adjusted log prices

    targets = pd.DataFrame(index=dxy.index)
    targets["dxy_close"] = dxy
    combo_aligned = combo.reindex(targets.index, method="ffill")
    targets["combo_log_index"] = combo_aligned
    return targets


def forward_returns(price: pd.Series, horizon_days: int) -> pd.Series:
    log_p = np.log(price) if price.name == "dxy_close" else price
    return log_p.shift(-horizon_days) - log_p


def main() -> None:
    print("Building evidence ledger (causal surprise scoring)...")
    evidence = build_evidence_ledger()
    evidence.to_csv(OUT_DIR / "usd_2023_evidence_ledger.csv", index=False)
    print(f"  {len(evidence)} scored evidence rows, dimensions: {evidence['dimension'].value_counts().to_dict()}")

    print("Building daily decayed state...")
    state = build_daily_state(evidence)
    state.to_csv(OUT_DIR / "usd_2023_daily_state.csv")
    label_counts = state["label"].value_counts().to_dict()
    print(f"  label counts: {label_counts}")

    print("Loading target price series (DXY + sign-adjusted EUR/USD+GBP/USD+USD/JPY combo)...")
    targets = build_target_returns()

    horizons = [1, 5, 20]
    results = []
    for target_name in ["dxy_close", "combo_log_index"]:
        price = targets[target_name]
        for h in horizons:
            fwd = forward_returns(price, h)
            fwd_reindexed = fwd.reindex(state.index, method="ffill")
            merged = pd.DataFrame({"label": state["label"], "fwd_ret": fwd_reindexed}).dropna()
            unconditional = merged["fwd_ret"]
            uncond_mean = float(unconditional.mean())
            for label in ["strengthening", "weakening"]:
                sub = merged.loc[merged["label"] == label, "fwd_ret"]
                if len(sub) < 5:
                    results.append({
                        "target": target_name, "horizon_days": h, "label": label,
                        "n": len(sub), "mean_fwd_ret": np.nan, "uncond_mean": uncond_mean,
                        "excess_vs_uncond": np.nan, "p_value": np.nan, "note": "too few obs",
                    })
                    continue
                excess = sub.values - uncond_mean
                res = block_bootstrap_mean(list(excess), block_size=max(1, h))
                results.append({
                    "target": target_name, "horizon_days": h, "label": label,
                    "n": len(sub), "mean_fwd_ret": float(sub.mean()), "uncond_mean": uncond_mean,
                    "excess_vs_uncond": res.point_estimate, "p_value": res.p_value,
                    "ci_low": res.ci_low, "ci_high": res.ci_high, "note": "",
                })

    results_df = pd.DataFrame(results)
    results_df.to_csv(OUT_DIR / "usd_2023_test_results.csv", index=False)
    print(results_df.to_string())
    print("\nDone. See", OUT_DIR)


if __name__ == "__main__":
    main()
