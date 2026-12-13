"""FX_H38 -- EUR/USD and GBP/USD: does a CONSENSUS extreme in CFTC
positioning -- leveraged-fund (momentum/CTA-driven, FX_H27) AND asset
-manager (real-money/fundamentally-driven, FX_H28) positioning both
crowded in the SAME direction simultaneously -- predict a stronger
forward tendency than either participant category alone?

Genuinely fresh, economically-motivated INTERACTION (RESEARCH_RULES.md Sec
0.5.11 -- an interaction requires a stated reason to exist before
testing it, not a blind combination): FX_H27 (leveraged funds alone) and
FX_H28 (asset managers alone) were each tested independently and closed
NULL-to-MARGINAL, with genuinely different, sometimes UNSTABLE cross
-block sign patterns for each category on its own. The stated reason
for this specific interaction: when BOTH a momentum-driven participant
class AND a fundamentally-driven participant class are simultaneously
crowded the same way, there is plausibly no marginal buyer or seller of
either type left standing on that side of the market -- a structurally
different, more fragile state than either measure being extreme in
isolation (where the OTHER participant class could still absorb further
flow). This is a genuinely new question, not a rescue of either already
-classified single-category result (Sec 0.5.13's own anti-rescue
discipline) -- neither FX_H27 nor FX_H28's own classification is altered
by this screen regardless of outcome.

Reuses FX_H27's own already-verified `report_date`/`effective_date`
causal-timing logic and rolling-52-week z-score convention verbatim for
BOTH participant categories (identical publication schedule applies to
every category within the same weekly CFTC report) -- no new date
arithmetic is introduced, so no new synthetic boundary test is required.

**Data source, `OHLC+COT`**: identical read-only-reused CFTC TFF corpus
as FX_H27/FX_H28 (`cftc_cot/{eurusd,gbpusd}_tff_weekly.csv` for
leveraged-fund, `..._tff_weekly_assetmgr.csv` for asset-manager).

Mechanism, both tested equally (Sec 45, name the loser): CONSENSUS
-EXTREME/CONTRARIAN (with no marginal buyer or seller of either
participant type left, a further adverse move forces BOTH momentum
-driven de-risking AND real-money rebalancing simultaneously, favoring a
sharper eventual REVERSAL than either measure predicts alone) vs.
GENUINE-CONVICTION/CONTINUATION (broad agreement across structurally
different participant types -- one momentum-driven, one fundamentally
-driven -- reflects genuinely strong, cross-validated information,
favoring CONTINUATION rather than reversal).

Primary output: for the CONSENSUS-LONG and CONSENSUS-SHORT subsets
(both categories simultaneously in the same-direction extreme tercile),
P(the forward 5/10/20-trading-day return matches the CONTRARIAN account)
tested against a null of 0.5 via block-bootstrap on the centered binary
match indicator. Mean signed return reported alongside as effect-size
context.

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

LEV_PATHS = {
    "EURUSD": Path(r"C:\Users\USER\Desktop\MNQ-Futures-trading\data\cftc_cot\eurusd_tff_weekly.csv"),
    "GBPUSD": Path(r"C:\Users\USER\Desktop\MNQ-Futures-trading\data\cftc_cot\gbpusd_tff_weekly.csv"),
}
ASSETMGR_PATHS = {
    "EURUSD": Path(r"C:\Users\USER\Desktop\MNQ-Futures-trading\data\cftc_cot\eurusd_tff_weekly_assetmgr.csv"),
    "GBPUSD": Path(r"C:\Users\USER\Desktop\MNQ-Futures-trading\data\cftc_cot\gbpusd_tff_weekly_assetmgr.csv"),
}


def _causal_zscore(df: pd.DataFrame, pct_col: str, out_col: str) -> pd.DataFrame:
    roll_mean = df[pct_col].rolling(ROLLING_WEEKS, min_periods=ROLLING_WEEKS).mean()
    roll_std = df[pct_col].rolling(ROLLING_WEEKS, min_periods=ROLLING_WEEKS).std()
    df[out_col] = (df[pct_col] - roll_mean) / roll_std
    return df


def load_lev(symbol: str) -> pd.DataFrame:
    df = pd.read_csv(LEV_PATHS[symbol], parse_dates=["report_date"]).sort_values("report_date").reset_index(drop=True)
    df["net_lev_pct"] = df["net_lev_position"] / df["open_interest"]
    df = _causal_zscore(df, "net_lev_pct", "lev_z")
    return df[["report_date", "lev_z"]].dropna()


def load_assetmgr(symbol: str) -> pd.DataFrame:
    df = pd.read_csv(ASSETMGR_PATHS[symbol], parse_dates=["report_date"]).sort_values("report_date").reset_index(drop=True)
    df["net_assetmgr_pct"] = df["net_asset_mgr_position"] / df["open_interest"]
    df = _causal_zscore(df, "net_assetmgr_pct", "assetmgr_z")
    return df[["report_date", "assetmgr_z"]].dropna()


def build_events(daily: pd.DataFrame, lev: pd.DataFrame, assetmgr: pd.DataFrame) -> pd.DataFrame:
    """Merges both categories on their shared report_date, computes the
    identical effective_date CFTC publication-lag buffer used by FX_H27
    (report_date + 4 calendar days), and finds the first FX trading day
    on or after that date -- fully causal by construction, identical
    timing logic already verified at FX_H27."""
    merged = pd.merge(lev, assetmgr, on="report_date", how="inner")
    merged["effective_date"] = merged["report_date"] + pd.Timedelta(days=4)

    daily_dates = daily.index.to_numpy()
    closes = daily["close"].to_numpy()
    n = len(daily)

    rows = []
    for _, r in merged.iterrows():
        eff = np.datetime64(r["effective_date"].date())
        pos = np.searchsorted(daily_dates, eff, side="left")
        if pos >= n:
            continue
        rec = {"entry_date": daily.index[pos], "lev_z": r["lev_z"], "assetmgr_z": r["assetmgr_z"]}
        for h in FORWARD_TRADING_DAYS:
            fwd_pos = pos + h
            rec[f"fwd_{h}d"] = np.log(closes[fwd_pos] / closes[pos]) if fwd_pos < n else np.nan
        rows.append(rec)

    if not rows:
        cols = ["lev_z", "assetmgr_z"] + [f"fwd_{h}d" for h in FORWARD_TRADING_DAYS]
        return pd.DataFrame(columns=cols, index=pd.DatetimeIndex([], name="entry_date"))
    events = pd.DataFrame(rows).drop_duplicates(subset="entry_date").set_index("entry_date")
    events.index = pd.to_datetime(events.index)
    return events.sort_index()


def run_block(events: pd.DataFrame, start: str, end: str, label: str):
    print(f"\n{'=' * 90}\n{label}\n{'=' * 90}")
    block = events[(events.index >= pd.Timestamp(start)) & (events.index <= pd.Timestamp(end))]
    if len(block) < 20:
        print(f"  n={len(block)}, too few obs, skipping")
        return

    lev_lo = block["lev_z"].quantile(EXTREME_TERCILE)
    lev_hi = block["lev_z"].quantile(1 - EXTREME_TERCILE)
    am_lo = block["assetmgr_z"].quantile(EXTREME_TERCILE)
    am_hi = block["assetmgr_z"].quantile(1 - EXTREME_TERCILE)

    consensus_long = block[(block["lev_z"] >= lev_hi) & (block["assetmgr_z"] >= am_hi)]
    consensus_short = block[(block["lev_z"] <= lev_lo) & (block["assetmgr_z"] <= am_lo)]

    for name, sub, contrarian_dir in [
        ("CONSENSUS-LONG (both crowded long; contrarian predicts DOWN)", consensus_long, -1),
        ("CONSENSUS-SHORT (both crowded short; contrarian predicts UP)", consensus_short, +1),
    ]:
        print(f"\n  {name}: n={len(sub):,}")
        if len(sub) < 15:
            print("    too few obs, skipping")
            continue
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
    print(f"Loading {symbol} CFTC leveraged-fund + asset-manager COT data (read-only, sibling project)...")
    lev = load_lev(symbol)
    assetmgr = load_assetmgr(symbol)
    print(f"  leveraged-fund reports: {len(lev):,}, asset-manager reports: {len(assetmgr):,}")

    events = build_events(daily, lev, assetmgr)
    print(f"Total causal joint-COT entry events: {len(events):,}")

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
