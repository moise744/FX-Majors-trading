"""FX_H32 -- EUR/USD and GBP/USD: does the US Economic Policy
Uncertainty (EPU) index, at an extreme relative to its own trailing
2-year history, predict the following 1/2/4-week direction of the
underlying spot pair?

Genuinely fresh mechanism and fifth new data source under RESEARCH_RULES.md
v1.3's own Sec 0.5 philosophy (after FX_H27-31's own COT/DXY/VIX/FOMC
screens). Mechanism, both tested equally (Sec 45, name the loser):
RISK-OFF/DOLLAR-DEMAND (elevated policy uncertainty depresses risk
appetite and drives safe-haven USD demand, predicting EUR/USD and
GBP/USD WEAKNESS) vs. ALREADY-PRICED-IN/MEAN-REVERSION (uncertainty
itself is a slow-moving, well-covered index; an extreme reading is
already reflected in price by the time the index itself is computed,
and if anything predicts a subsequent CALMING/reversion) -- direction
not assumed in advance.

**Data source, `OHLC+EPU`**: the Baker/Bloom/Davis US Economic Policy
Uncertainty index, monthly, read-only reused from the sibling MNQ/
XAU-USD program's own already-downloaded corpus (`C:\\Users\\USER\\
Desktop\\MNQ-Futures-trading\\data\\external_macro\\epu_monthly.csv`,
long historical coverage through 2026-07) -- an engineering-judgment
reuse (RESEARCH_RULES.md Sec 106.3), never treated as evidence for this program
until independently tested here.

**Causal-availability determination (Sec 0.5.6)**: each row's own
`date` column represents the FIRST DAY of the month the EPU value
describes (e.g. "2020-01-01" = January 2020's own EPU reading) -- but a
news-count-based monthly index of this kind cannot itself be computed
and published until AFTER that month has fully ended. This script
treats the value as genuinely knowable no earlier than the first day of
the FOLLOWING month plus a 5-calendar-day buffer (a conservative,
disclosed engineering-judgment estimate of typical compilation/
publication lag for this kind of index, since no exact official
publish-date calendar for this specific series is available in this
environment) -- `effective_date = date + 1 month + 5 days`.

Primary output: for each within-block EPU-level regime (extreme
terciles of a causal trailing 24-month rolling z-score), P(the forward
5/10/20-trading-day return matches the RISK-OFF/DOLLAR-DEMAND account's
own predicted direction, i.e. DOWN following an extreme-HIGH-EPU
reading) tested against a null of 0.5 via block-bootstrap on the
centered binary match indicator. Mean signed return reported alongside
as effect-size context.

Discovery-phase screen (RESEARCH_RULES.md Sec 58) -- NOT a formal pre-registered
hypothesis, no variant budget consumed. Development 2019-2022,
validation 2023-2025, EUR/USD and GBP/USD independently.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
import pandas as pd

from engine.corpus import load_range
from engine.features.significance import block_bootstrap_mean
from fx_h12_prior_week_level_breakout_probability import build_daily_ohlc

DEV_START, DEV_END = "2019-01-01", "2022-12-31"
VAL_START, VAL_END = "2023-01-01", "2025-12-31"
BLOCK_SIZE = 4
FORWARD_TRADING_DAYS = [5, 10, 20]
ROLLING_MONTHS = 24
EXTREME_TERCILE = 1 / 3
PUBLISH_LAG_DAYS = 5  # disclosed engineering-judgment buffer, see module docstring
EPU_PATH = Path(r"C:\Users\USER\Desktop\MNQ-Futures-trading\data\external_macro\epu_monthly.csv")


def load_epu() -> pd.DataFrame:
    df = pd.read_csv(EPU_PATH, parse_dates=["date"])
    df = df.drop_duplicates(subset="date").sort_values("date").reset_index(drop=True)
    roll_mean = df["epu"].rolling(ROLLING_MONTHS, min_periods=ROLLING_MONTHS).mean()
    roll_std = df["epu"].rolling(ROLLING_MONTHS, min_periods=ROLLING_MONTHS).std()
    df["epu_z"] = (df["epu"] - roll_mean) / roll_std
    df["effective_date"] = df["date"] + pd.DateOffset(months=1) + pd.Timedelta(days=PUBLISH_LAG_DAYS)
    return df.dropna(subset=["epu_z"])


def build_events(daily: pd.DataFrame, epu: pd.DataFrame) -> pd.DataFrame:
    daily_dates = daily.index.to_numpy()
    closes = daily["close"].to_numpy()
    n = len(daily)

    rows = []
    for _, r in epu.iterrows():
        eff = np.datetime64(r["effective_date"].date())
        pos = np.searchsorted(daily_dates, eff, side="left")
        if pos >= n:
            continue
        rec = {"entry_date": daily.index[pos], "epu_z": r["epu_z"], "epu_month": r["date"]}
        for h in FORWARD_TRADING_DAYS:
            fwd_pos = pos + h
            rec[f"fwd_{h}d"] = np.log(closes[fwd_pos] / closes[pos]) if fwd_pos < n else np.nan
        rows.append(rec)

    events = pd.DataFrame(rows).drop_duplicates(subset="entry_date").set_index("entry_date")
    events.index = pd.to_datetime(events.index)
    return events.sort_index()


def run_block(events: pd.DataFrame, start: str, end: str, label: str):
    print(f"\n{'=' * 90}\n{label}\n{'=' * 90}")
    block = events[(events.index >= pd.Timestamp(start)) & (events.index <= pd.Timestamp(end))]
    if len(block) < 12:
        print(f"  n={len(block)}, too few obs, skipping")
        return

    lo = block["epu_z"].quantile(EXTREME_TERCILE)
    hi = block["epu_z"].quantile(1 - EXTREME_TERCILE)
    extreme_low_epu = block[block["epu_z"] <= lo]    # unusually CALM (low uncertainty)
    extreme_high_epu = block[block["epu_z"] >= hi]   # unusually elevated uncertainty

    for name, sub, riskoff_dir in [
        ("Extreme HIGH EPU (risk-off account predicts DOWN)", extreme_high_epu, -1),
        ("Extreme LOW EPU / calm (risk-off account predicts UP)", extreme_low_epu, +1),
    ]:
        print(f"\n  {name}: n={len(sub):,}")
        for h in FORWARD_TRADING_DAYS:
            fwd = sub[f"fwd_{h}d"].dropna()
            if len(fwd) < 8:
                print(f"    {h}d: too few obs, skipping")
                continue
            riskoff_signed = fwd * riskoff_dir
            match = (riskoff_signed > 0).astype(int)
            centered_match = (match - 0.5).tolist()
            res = block_bootstrap_mean(centered_match, block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
            p_riskoff = res.point_estimate + 0.5
            ret_res = block_bootstrap_mean(riskoff_signed.tolist(), block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
            sig = "SIGNIFICANT" if res.p_value < 0.05 else "not significant"
            print(f"    {h}d: n={len(fwd):,}, P(risk-off account wins)={p_riskoff:.3f}, "
                  f"p(vs 0.5)={res.p_value:.4f} [{sig}], "
                  f"mean signed return={ret_res.point_estimate:+.6f} (p={ret_res.p_value:.4f})")


def main(symbol: str):
    print(f"Loading {symbol} 1-minute corpus (2019-2025)...")
    m1 = load_range(symbol, "2019-01-01", "2025-12-31")
    daily = build_daily_ohlc(m1)
    print("Loading US EPU monthly index (read-only, sibling project)...")
    epu = load_epu()
    print(f"  EPU months with valid 24-month z-score: {len(epu):,} "
          f"({epu['date'].min().date()} .. {epu['date'].max().date()})")

    events = build_events(daily, epu)
    print(f"Total causal EPU entry events: {len(events):,}")

    run_block(events, DEV_START, DEV_END, f"DEVELOPMENT block ({DEV_START}..{DEV_END}) -- {symbol}")
    run_block(events, VAL_START, VAL_END, f"VALIDATION block ({VAL_START}..{VAL_END}) -- {symbol}")

    print(f"\n{'=' * 90}\nDiscovery-phase conclusion (not a formal hypothesis; no variant budget consumed)")
    print("=" * 90)


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--symbol", default="EURUSD")
    args = p.parse_args()
    main(args.symbol)
