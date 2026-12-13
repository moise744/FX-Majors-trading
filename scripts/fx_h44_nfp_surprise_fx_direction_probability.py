"""FX_H44 -- Nonfarm Payrolls surprise (actual vs. real historical
market consensus) predicts USD-pair forward direction: this program's
FIRST direct test of genuine economic-data surprise against historical
FX price -- distinct from FX_H39-43's own COT-positioning/volatility-
regime conditioning of already-established technical patterns.

See reports/RESEARCH_LEDGER.md for the full pre-registered mechanism,
named-loser reasoning, causal-timing verification, and falsification
criterion (frozen before this script was ever run).

Discovery-phase screen (RESEARCH_RULES.md Sec 58), budget-free. Development
2019-01..2022-12, validation 2023-01..2024-12 (a disclosed PARTIAL
validation window -- the econ-calendar source itself ends 2024-12, so
2025's own NFP releases are not covered; corrects an earlier lexicographic
-string-comparison coverage-check bug, caught before running any real
test -- see RESEARCH_LEDGER.md). EUR/USD, GBP/USD, USD/JPY tested
independently. Labeled `OHLC+econ-surprise`.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
import pandas as pd

from engine.corpus import load_range
from engine.features.significance import block_bootstrap_mean

ECON_CAL_PATH = Path(r"C:\Users\USER\Desktop\MNQ-Futures-trading\data\econ_calendar\Economic_calendar_US.csv")
FORWARD_HORIZONS_MIN = [15, 30, 60, 240]
BLOCK_SIZE = 4  # ~1 event per month, matching the COT/monthly-event convention elsewhere
DEV_START, DEV_END = "2019-01-01", "2022-12-31"
VAL_START, VAL_END = "2023-01-01", "2024-12-31"

# EUR/USD and GBP/USD: USD is the quote currency -- USD strength => pair FALLS (sign -1
# relative to predicted USD-strength direction). USD/JPY: USD is the base currency -- USD
# strength => pair RISES (sign +1).
PAIR_USD_SIGN = {"EURUSD": -1, "GBPUSD": -1, "USDJPY": +1}


def parse_k(val) -> float:
    """Parses a 'NNNK' or 'NNN' string into raw thousands (float)."""
    if pd.isna(val):
        return np.nan
    s = str(val).strip().upper().replace(",", "")
    if s.endswith("K"):
        return float(s[:-1])
    if s.endswith("M"):
        return float(s[:-1]) * 1000.0
    try:
        return float(s)
    except ValueError:
        return np.nan


def load_nfp_events() -> pd.DataFrame:
    df = pd.read_csv(ECON_CAL_PATH, low_memory=False)
    nfp = df[df["event"].str.contains("Nonfarm Payrolls", na=False) & (df["importance"] == "high")].copy()
    nfp["dt_raw"] = pd.to_datetime(nfp["date"] + " " + nfp["time"], format="%d/%m/%Y %H:%M")
    # Verified causal-timing rule (see RESEARCH_LEDGER.md FX_H44 pre-registration):
    # true UTC release timestamp = displayed_time - 1 hour.
    nfp["release_utc"] = (nfp["dt_raw"] - pd.Timedelta(hours=1)).dt.tz_localize("UTC")
    nfp["actual_k"] = nfp["actual"].apply(parse_k)
    nfp["forecast_k"] = nfp["forecast"].apply(parse_k)
    nfp["surprise_k"] = nfp["actual_k"] - nfp["forecast_k"]
    nfp = nfp.dropna(subset=["surprise_k"])
    nfp = nfp[nfp["surprise_k"] != 0]  # exclude exact-match events (no directional prediction)
    return nfp.sort_values("release_utc")[["release_utc", "actual_k", "forecast_k", "surprise_k"]]


def run_pair(symbol: str, events: pd.DataFrame, start: str, end: str, label: str):
    print(f"\n{'=' * 100}\n{symbol} -- {label}\n{'=' * 100}")
    block_events = events[(events["release_utc"] >= pd.Timestamp(start, tz="UTC")) &
                           (events["release_utc"] <= pd.Timestamp(end, tz="UTC"))]
    if len(block_events) < 10:
        print(f"  n events: {len(block_events)}, too few, skipping")
        return None

    m1 = load_range(symbol, start, str(pd.Timestamp(end) + pd.Timedelta(days=1))[:10])
    log_close = np.log(m1["close"])
    usd_sign = PAIR_USD_SIGN[symbol]

    print(f"  n NFP events: {len(block_events):,}")
    results = {}
    for h_min in FORWARD_HORIZONS_MIN:
        matches, rets = [], []
        for _, ev in block_events.iterrows():
            release_ts = ev["release_utc"]
            # Find the first bar at or after the release timestamp (causal entry point).
            idx = log_close.index.searchsorted(release_ts, side="left")
            fwd_idx = idx + h_min
            if idx >= len(log_close) or fwd_idx >= len(log_close):
                continue
            entry_price = log_close.iloc[idx]
            fwd_price = log_close.iloc[fwd_idx]
            raw_ret = fwd_price - entry_price
            # Predicted direction: positive NFP surprise -> USD strengthens -> pair moves by
            # usd_sign in that direction. "Matches" if the pair's own actual move aligns with
            # the sign of (surprise * usd_sign).
            predicted_sign = np.sign(ev["surprise_k"]) * usd_sign
            ret_in_predicted_direction = raw_ret * predicted_sign
            matches.append(1.0 if ret_in_predicted_direction > 0 else 0.0)
            rets.append(ret_in_predicted_direction)

        if len(matches) < 10:
            print(f"  horizon={h_min}m: too few obs, skipping")
            continue
        match_centered = np.array(matches) - 0.5
        res_p = block_bootstrap_mean(match_centered.tolist(), block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
        res_mean = block_bootstrap_mean(rets, block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
        p_match = res_p.point_estimate + 0.5
        sig = "SIGNIFICANT" if res_p.p_value < 0.05 else "not significant"
        print(f"  horizon={h_min}m: n={len(matches):,} P(matches transmission account)={p_match:.4f} "
              f"p={res_p.p_value:.4f} [{sig}]  mean_ret_in_predicted_dir={res_mean.point_estimate:+.6f} "
              f"(p={res_mean.p_value:.4f})")
        results[h_min] = (p_match, res_p.p_value, res_mean.point_estimate, res_mean.p_value, len(matches))
    return results


def main():
    events = load_nfp_events()
    print(f"Total usable NFP events (nonzero surprise, valid timestamp): {len(events):,}")
    print(f"Date range: {events['release_utc'].min()} .. {events['release_utc'].max()}")

    for symbol in ["EURUSD", "GBPUSD", "USDJPY"]:
        run_pair(symbol, events, DEV_START, DEV_END, f"DEVELOPMENT ({DEV_START}..{DEV_END})")
        run_pair(symbol, events, VAL_START, VAL_END, f"VALIDATION ({VAL_START}..{VAL_END})")


if __name__ == "__main__":
    main()
