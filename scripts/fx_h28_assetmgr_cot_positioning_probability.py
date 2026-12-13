"""FX_H28 -- EUR/USD and GBP/USD: does CFTC "Traders in Financial
Futures" ASSET-MANAGER net positioning, at an extreme relative to its
own trailing 52-week history, predict the following 1/2/4-week
direction of the underlying spot pair?

Directly complements FX_H27 (leveraged-fund/momentum-flow positioning,
NULL on EUR/USD, MARGINAL-contrarian on GBP/USD extreme-long) --
genuinely distinct participant category with a genuinely different
proposed mechanism, not a re-run of the same test on the same data.
Asset managers (real-money, benchmark-driven institutional accounts)
are traditionally read in COT commentary as slower-moving, more
fundamentally-driven than leveraged funds' own momentum/CTA-style flow
-- this screen asks whether that distinction shows up as a genuinely
different (informed-continuation, not momentum-contrarian) directional
signature.

**Data source, `OHLC+COT`**: CFTC TFF asset-manager-category weekly net
positioning, read-only reused from the sibling MNQ/XAU-USD program's own
already-downloaded corpus (`C:\\Users\\USER\\Desktop\\MNQ-Futures-trading
\\data\\cftc_cot\\{eurusd,gbpusd}_tff_weekly_assetmgr.csv`) -- an
engineering-judgment reuse (RESEARCH_RULES.md Sec 106.3), never treated as
evidence for this program until independently tested here.

**Causal-availability determination (Sec 0.5.6)**: identical CFTC
publication schedule already verified and applied at FX_H27 --
`report_date` (a Tuesday) is not public until 3:30pm ET the following
Friday; `effective_date = report_date + 4 calendar days` (a deliberately
conservative buffer past bare-minimum availability), entry at the first
trading day on or after that date, using that day's own close.

Mechanism, both tested equally (Sec 45, name the loser): INFORMED
-CONTINUATION (asset managers are slower, fundamentally-driven, real
-money accounts -- an extreme position reflects a genuine, still
-unfolding institutional view that continues to be right, the structural
opposite of FX_H27's own momentum/leveraged-fund account) vs. CONTRARIAN
(even real-money positioning becomes a crowded trade at an extreme,
eventually exhausting itself against fresh, opposing flow) -- direction
not assumed in advance.

Primary output: for each week's own COT-driven entry, P(the forward
5/10/20-trading-day return, from the entry day's own close, matches the
position's own sign, i.e. the CONTINUATION account) tested against a
null of 0.5 via block-bootstrap on the centered binary match indicator.
Mean signed return reported alongside as effect-size context.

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
ROLLING_WEEKS = 52
EXTREME_TERCILE = 1 / 3

COT_PATHS = {
    "EURUSD": Path(r"C:\Users\USER\Desktop\MNQ-Futures-trading\data\cftc_cot\eurusd_tff_weekly_assetmgr.csv"),
    "GBPUSD": Path(r"C:\Users\USER\Desktop\MNQ-Futures-trading\data\cftc_cot\gbpusd_tff_weekly_assetmgr.csv"),
}


def load_cot(symbol: str) -> pd.DataFrame:
    path = COT_PATHS[symbol]
    df = pd.read_csv(path, parse_dates=["report_date"])
    df = df.sort_values("report_date").reset_index(drop=True)
    df["net_am_pct"] = df["net_asset_mgr_position"] / df["open_interest"]
    roll_mean = df["net_am_pct"].rolling(ROLLING_WEEKS, min_periods=ROLLING_WEEKS).mean()
    roll_std = df["net_am_pct"].rolling(ROLLING_WEEKS, min_periods=ROLLING_WEEKS).std()
    df["am_z"] = (df["net_am_pct"] - roll_mean) / roll_std
    df["effective_date"] = df["report_date"] + pd.Timedelta(days=4)
    return df.dropna(subset=["am_z"])


def build_events(daily: pd.DataFrame, cot: pd.DataFrame) -> pd.DataFrame:
    daily_dates = daily.index.to_numpy()
    closes = daily["close"].to_numpy()
    n = len(daily)

    rows = []
    for _, r in cot.iterrows():
        eff = np.datetime64(r["effective_date"].date())
        pos = np.searchsorted(daily_dates, eff, side="left")
        if pos >= n:
            continue
        rec = {"entry_date": daily.index[pos], "am_z": r["am_z"], "report_date": r["report_date"]}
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

    lo = block["am_z"].quantile(EXTREME_TERCILE)
    hi = block["am_z"].quantile(1 - EXTREME_TERCILE)
    extreme_short_am = block[block["am_z"] <= lo]
    extreme_long_am = block[block["am_z"] >= hi]

    for name, sub, continuation_dir in [
        ("Extreme LONG asset-mgr positioning (continuation predicts UP)", extreme_long_am, +1),
        ("Extreme SHORT asset-mgr positioning (continuation predicts DOWN)", extreme_short_am, -1),
    ]:
        print(f"\n  {name}: n={len(sub):,}")
        for h in FORWARD_TRADING_DAYS:
            fwd = sub[f"fwd_{h}d"].dropna()
            if len(fwd) < 15:
                print(f"    {h}d: too few obs, skipping")
                continue
            continuation_signed = fwd * continuation_dir
            match = (continuation_signed > 0).astype(int)
            centered_match = (match - 0.5).tolist()
            res = block_bootstrap_mean(centered_match, block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
            p_continuation = res.point_estimate + 0.5
            ret_res = block_bootstrap_mean(continuation_signed.tolist(), block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
            sig = "SIGNIFICANT" if res.p_value < 0.05 else "not significant"
            print(f"    {h}d: n={len(fwd):,}, P(continuation wins)={p_continuation:.3f}, "
                  f"p(vs 0.5)={res.p_value:.4f} [{sig}], "
                  f"mean signed continuation return={ret_res.point_estimate:+.6f} (p={ret_res.p_value:.4f})")


def main(symbol: str):
    print(f"Loading {symbol} 1-minute corpus (2019-2025)...")
    m1 = load_range(symbol, "2019-01-01", "2025-12-31")
    daily = build_daily_ohlc(m1)
    print(f"Loading {symbol} CFTC asset-manager COT data (read-only, sibling project)...")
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
