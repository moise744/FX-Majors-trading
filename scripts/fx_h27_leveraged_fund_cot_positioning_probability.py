"""FX_H27 -- EUR/USD and GBP/USD: does CFTC "Traders in Financial
Futures" LEVERAGED-FUND net positioning, at an extreme relative to its
own trailing 52-week history, predict the following 1/2/4-week
direction of the underlying spot pair?

**The program's first screen under RESEARCH_RULES.md v1.3's own Sec 0.5
philosophy shift** -- genuinely mechanism-first, and genuinely
data-source-agnostic: this is the first FX-Majors-trading screen to use
ANY data source beyond the Dukascopy OHLC+spread corpus. Never before
tested in this program (FX_H1-FX_H26 were all OHLC-only).

**Data source and its own read-only reuse** (Sec 0.5.5/0.5.12,
established fact): CFTC's own weekly "Traders in Financial Futures"
disaggregated report for the EUR/USD and GBP/USD futures contracts
(Chicago Mercantile Exchange), leveraged-fund category. This project
does not itself hold this data; it is READ-ONLY reused from a sibling
program's own already-downloaded, already-cleaned corpus on this same
machine (`C:\\Users\\USER\\Desktop\\MNQ-Futures-trading\\data\\cftc_cot\\
{eurusd,gbpusd}_tff_weekly.csv`) -- an engineering-judgment reuse
(RESEARCH_RULES.md Sec 106.3: free, public CFTC data, already verified and
parsed there, no new download needed), never treated as evidence for
THIS program until independently tested here on FX price data, which is
exactly what this screen does. Nothing in the sibling project is
modified.

**Causal-availability determination (Sec 0.5.6, required before any
use)**: each CFTC report's own `report_date` is a Tuesday and describes
positions AS OF that Tuesday's close -- but the report itself is not
published until 3:30pm ET the FOLLOWING FRIDAY (a well-documented,
fixed CFTC publication schedule). Using `report_date` directly as the
"known" date would be a straightforward lookahead bug. This script
instead computes `effective_date = report_date + 4 calendar days`
(Tuesday -> the following Saturday, i.e. one full calendar day AFTER
the Friday 3:30pm ET publication) as the earliest date the information
is genuinely public, then finds the first EUR/USD or GBP/USD trading
day strictly on or after that `effective_date` and uses THAT day's own
close as the entry point -- a deliberately conservative buffer beyond
the bare minimum (immediate use at Friday's own close), since Friday
3:30pm ET publication is very late in that day's own liquid FX session
and this project's own daily bars are UTC-calendar-day, not NY-close,
aggregates (Sec 108's own coverage-verification discipline extended to
timing).

Mechanism, both tested equally (Sec 45, name the loser): CONTRARIAN
(leveraged funds are momentum/CTA-driven; a crowded extreme long or
short position reflects a trade that is running out of fresh buyers/
sellers to extend it, favoring an eventual REVERSAL once the marginal
leveraged participant is already positioned) vs. MOMENTUM/INFORMED-FLOW
(the positioning extreme reflects a genuine, still-unfolding directional
view that continues to be right, favoring CONTINUATION) -- direction
not assumed in advance.

Primary output: for each week's own COT-driven entry, P(the forward
5/10/20-trading-day return, from the entry day's own close, matches the
position's own sign) tested against a null of 0.5 via block-bootstrap
on the centered binary match indicator. Mean signed return reported
alongside as effect-size context, not the primary test.

Discovery-phase screen (RESEARCH_RULES.md Sec 58) -- NOT a formal pre-registered
hypothesis, no variant budget consumed. Development 2019-2022,
validation 2023-2025, EUR/USD and GBP/USD independently. Labeled
`OHLC+COT` per Sec 0.5.12.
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
FORWARD_TRADING_DAYS = [5, 10, 20]  # roughly 1 / 2 / 4 weeks
ROLLING_WEEKS = 52
EXTREME_TERCILE = 1 / 3

COT_PATHS = {
    "EURUSD": Path(r"C:\Users\USER\Desktop\MNQ-Futures-trading\data\cftc_cot\eurusd_tff_weekly.csv"),
    "GBPUSD": Path(r"C:\Users\USER\Desktop\MNQ-Futures-trading\data\cftc_cot\gbpusd_tff_weekly.csv"),
}


def load_cot(symbol: str) -> pd.DataFrame:
    path = COT_PATHS[symbol]
    df = pd.read_csv(path, parse_dates=["report_date"])
    df = df.sort_values("report_date").reset_index(drop=True)
    df["net_lev_pct"] = df["net_lev_position"] / df["open_interest"]
    # Causal rolling z-score: at report t, uses only reports up to and including t
    # (all already public knowledge once t's own report is itself public -- the
    # lookahead risk here is entirely about WHEN report t itself becomes public,
    # handled separately via effective_date below, not about this rolling window).
    roll_mean = df["net_lev_pct"].rolling(ROLLING_WEEKS, min_periods=ROLLING_WEEKS).mean()
    roll_std = df["net_lev_pct"].rolling(ROLLING_WEEKS, min_periods=ROLLING_WEEKS).std()
    df["lev_z"] = (df["net_lev_pct"] - roll_mean) / roll_std
    # CFTC publication schedule: report_date is a Tuesday, published the following
    # Friday at 3:30pm ET. +4 calendar days = Tuesday -> the Saturday after that
    # Friday, a deliberately conservative buffer beyond bare-minimum availability.
    df["effective_date"] = df["report_date"] + pd.Timedelta(days=4)
    return df.dropna(subset=["lev_z"])


def build_events(daily: pd.DataFrame, cot: pd.DataFrame) -> pd.DataFrame:
    """For each COT report, finds the first EUR/USD or GBP/USD trading day
    on or after that report's own effective_date, and records the forward
    signed return from that day's own close -- fully causal by construction."""
    daily_dates = daily.index.to_numpy()
    closes = daily["close"].to_numpy()
    n = len(daily)

    rows = []
    for _, r in cot.iterrows():
        eff = np.datetime64(r["effective_date"].date())
        pos = np.searchsorted(daily_dates, eff, side="left")
        if pos >= n:
            continue
        rec = {"entry_date": daily.index[pos], "lev_z": r["lev_z"], "report_date": r["report_date"]}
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
    if len(block) < 20:
        print(f"  n={len(block)}, too few obs, skipping")
        return

    lo = block["lev_z"].quantile(EXTREME_TERCILE)
    hi = block["lev_z"].quantile(1 - EXTREME_TERCILE)
    extreme_short_lev = block[block["lev_z"] <= lo]   # leveraged funds unusually net-SHORT
    extreme_long_lev = block[block["lev_z"] >= hi]    # leveraged funds unusually net-LONG

    for name, sub, contrarian_dir in [
        ("Extreme LONG leveraged positioning (contrarian predicts DOWN)", extreme_long_lev, -1),
        ("Extreme SHORT leveraged positioning (contrarian predicts UP)", extreme_short_lev, +1),
    ]:
        print(f"\n  {name}: n={len(sub):,}")
        for h in FORWARD_TRADING_DAYS:
            fwd = sub[f"fwd_{h}d"].dropna()
            if len(fwd) < 15:
                print(f"    {h}d: too few obs, skipping")
                continue
            contrarian_signed = fwd * contrarian_dir
            match = (contrarian_signed > 0).astype(int)
            centered_match = (match - 0.5).tolist()
            res = block_bootstrap_mean(centered_match, block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
            p_contrarian = res.point_estimate + 0.5
            ret_res = block_bootstrap_mean(contrarian_signed.tolist(), block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
            sig = "SIGNIFICANT" if res.p_value < 0.05 else "not significant"
            print(f"    {h}d: n={len(fwd):,}, P(contrarian wins)={p_contrarian:.3f}, "
                  f"p(vs 0.5)={res.p_value:.4f} [{sig}], "
                  f"mean signed contrarian return={ret_res.point_estimate:+.6f} (p={ret_res.p_value:.4f})")


def main(symbol: str):
    print(f"Loading {symbol} 1-minute corpus (2019-2025)...")
    m1 = load_range(symbol, "2019-01-01", "2025-12-31")
    daily = build_daily_ohlc(m1)
    print(f"Loading {symbol} CFTC leveraged-fund COT data (read-only, sibling project)...")
    cot = load_cot(symbol)
    print(f"  COT reports with valid 52-week z-score: {len(cot):,} "
          f"({cot['report_date'].min().date()} .. {cot['report_date'].max().date()})")

    events = build_events(daily, cot)
    print(f"Total causal COT entry events: {len(events):,}")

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
