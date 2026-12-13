"""FX_H37 -- EUR/USD and GBP/USD: does the prior trading day's own change
in the US high-yield corporate credit spread (ICE BofA HY Master II
Option-Adjusted Spread, BAMLH0A0HYM2) predict the following day's own FX
direction?

Genuinely fresh asset class and data source under RESEARCH_RULES.md v1.3's own
Sec 0.5 philosophy -- credit-market stress, distinct from every risk
-appetite proxy already tested (VIX level FX_H30, VIX term-structure
FX_H35, EPU FX_H32) -- a widening HY spread reflects deteriorating
credit-market conditions and tightening financial conditions specifically,
a genuinely different transmission channel from equity-implied-volatility
-based fear gauges even though both are commonly read as "risk-off."

**Data source, `OHLC+credit-spread`**: ICE BofA US High Yield Master II
OAS, read-only reused from the sibling MNQ/XAU-USD program's own corpus
(`external_macro/fred_bamlh0a0hym2.csv`). **Disclosed coverage
limitation** (already flagged in this project's own Sec 108/reference_
ice_bofa_fred_blocked.md): FRED's own copy of this series is blocked to
~2023-08-14 onward, roughly 3 years -- far short of this program's own
usual 2019-2022/2023-2025 split. A narrower, honestly-labeled within
-window dev(2023-08-14..2024-12-31)/validation(2025-01-01..2025-12-31)
split is used instead (the HY series itself extends to 2026-08, but this
project's own FX corpus is currently compiled only through 2025-12-31,
which is the actually-binding constraint here), mirroring the sibling
MNQ program's own established precedent for other narrow-coverage series
(e.g. this project's own FX_H32/FX_H34).

**Causal-availability determination (Sec 0.5.6)**: BAMLH0A0HYM2 is a
genuine end-of-trading-day bond-index calculation (no CFTC-report-style
multi-day publish lag) -- identical timing discipline to FX_H29's own
DXY construction: backward as-of join on calendar date, forward FX
-return window begins at the FOLLOWING FX trading day, never the same
day as the reading used. Uses the DAY-OVER-DAY CHANGE, not the raw
level, per this project's own already-learned FX_H33 lesson (a slow
-trending level is a weaker, more confound-prone construction than its
own day-to-day change) -- and this script prints both the spread
-change's own lag-1 autocorrelation and the SAME-DAY contemporaneous
correlation with FX returns alongside every result, applying that same
lesson PROACTIVELY (per FX_H34's own established practice) rather than
only investigating after an unexpectedly clean result.

Mechanism, both tested equally (Sec 45, name the loser): WIDENING
-SPREAD/RISK-OFF (a rising HY spread reflects genuine, still-unfolding
deterioration in credit-market risk appetite and tightening financial
conditions; the named loser is a carry-trade-funded EUR/GBP-denominated
long forced to de-risk as credit conditions tighten, predicting EUR/USD,
GBP/USD WEAKNESS -- the same USD-safe-haven-flight account already
tested via VIX and VIX-term-structure) vs. CONTRARIAN/ALREADY-PRICED-IN
(credit and FX markets are both professionally, continuously monitored;
a lagged relationship would only appear if yesterday's move was an
overreaction the market then partially corrects).

Primary output: P(the forward 1/3/5-trading-day FX return matches the
negative of yesterday's spread-change sign, i.e. the WIDENING-SPREAD/
RISK-OFF account) tested against a null of 0.5 via block-bootstrap on
the centered binary match indicator. Mean signed return reported
alongside as effect-size context.

Discovery-phase screen (RESEARCH_RULES.md Sec 58) -- NOT a formal pre-registered
hypothesis, no variant budget consumed.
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

DEV_START, DEV_END = "2023-08-14", "2024-12-31"
VAL_START, VAL_END = "2025-01-01", "2025-12-31"  # capped at this project's own FX corpus coverage (through 2025-12-31)
BLOCK_SIZE = 5
FORWARD_TRADING_DAYS = [1, 3, 5]
HY_PATH = Path(r"C:\Users\USER\Desktop\MNQ-Futures-trading\data\external_macro\fred_bamlh0a0hym2.csv")


def load_hy_spread() -> pd.DataFrame:
    df = pd.read_csv(HY_PATH, parse_dates=["observation_date"]).rename(
        columns={"observation_date": "date", "BAMLH0A0HYM2": "spread"})
    df = df.dropna(subset=["spread"]).drop_duplicates(subset="date").sort_values("date").reset_index(drop=True)
    df["spread_chg"] = df["spread"].diff()
    return df.dropna(subset=["spread_chg"])


def build_events(daily: pd.DataFrame, hy: pd.DataFrame) -> pd.DataFrame:
    cols = ["spread_chg"] + [f"fwd_{h}d" for h in FORWARD_TRADING_DAYS]
    if len(hy) == 0:
        return pd.DataFrame(columns=cols, index=pd.DatetimeIndex([], name="entry_date"))
    fx_dates = pd.DataFrame({"fx_date": daily.index})
    merged = pd.merge_asof(
        fx_dates.sort_values("fx_date"), hy[["date", "spread_chg"]].sort_values("date"),
        left_on="fx_date", right_on="date", direction="backward",
    ).set_index("fx_date")
    merged = merged.dropna(subset=["spread_chg"])

    closes = daily["close"].to_numpy()
    n = len(daily)
    date_to_pos = {d: i for i, d in enumerate(daily.index)}

    rows = []
    for fx_date, r in merged.iterrows():
        pos = date_to_pos[fx_date]
        entry_pos = pos + 1  # the FOLLOWING FX trading day -- never the same day as the reading
        if entry_pos >= n:
            continue
        rec = {"entry_date": daily.index[entry_pos], "spread_chg": r["spread_chg"]}
        for h in FORWARD_TRADING_DAYS:
            fwd_pos = entry_pos + h
            rec[f"fwd_{h}d"] = np.log(closes[fwd_pos] / closes[entry_pos]) if fwd_pos < n else np.nan
        rows.append(rec)

    if not rows:
        return pd.DataFrame(columns=cols, index=pd.DatetimeIndex([], name="entry_date"))
    events = pd.DataFrame(rows).drop_duplicates(subset="entry_date").set_index("entry_date")
    events.index = pd.to_datetime(events.index)
    return events.sort_index()


def print_diagnostics(daily: pd.DataFrame, hy: pd.DataFrame):
    """FX_H33's own lesson applied proactively (per FX_H34's established
    practice): print the external series' own lag-1 autocorrelation and
    its SAME-DAY contemporaneous correlation with FX returns alongside
    every result, so a decisively significant LAGGED relationship can be
    checked for the exact double-negative artifact that closed FX_H33."""
    sign = np.sign(hy["spread_chg"])
    same_sign_next = (sign == sign.shift(1)).iloc[1:]
    autocorr_p = same_sign_next.mean()

    fx_dates = pd.DataFrame({"fx_date": daily.index})
    merged = pd.merge_asof(
        fx_dates.sort_values("fx_date"), hy[["date", "spread_chg"]].sort_values("date"),
        left_on="fx_date", right_on="date", direction="backward",
    ).set_index("fx_date").dropna(subset=["spread_chg"])
    same_day_ret = daily["close"].pct_change().reindex(merged.index)
    contemp_corr = merged["spread_chg"].corr(same_day_ret)
    print(f"  [diagnostic] spread_chg lag-1 P(same sign as prior day)={autocorr_p:.3f} "
          f"(0.50=no autocorrelation); same-day contemporaneous corr(spread_chg, FX return)={contemp_corr:+.3f}")


def run_block(events: pd.DataFrame, start: str, end: str, label: str):
    print(f"\n{'=' * 90}\n{label}\n{'=' * 90}")
    block = events[(events.index >= pd.Timestamp(start)) & (events.index <= pd.Timestamp(end))]
    print(f"  n days: {len(block):,}")
    if len(block) < 45:
        print("  too few obs, skipping")
        return

    for h in FORWARD_TRADING_DAYS:
        fwd = block[f"fwd_{h}d"].dropna()
        sub = block.loc[fwd.index]
        riskoff_signed = fwd * (-np.sign(sub["spread_chg"]))  # WIDENING-SPREAD/RISK-OFF predicts negative FX return
        match = (riskoff_signed > 0).astype(int)
        centered_match = (match - 0.5).tolist()
        res = block_bootstrap_mean(centered_match, block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
        p_riskoff = res.point_estimate + 0.5
        ret_res = block_bootstrap_mean(riskoff_signed.tolist(), block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
        sig = "SIGNIFICANT" if res.p_value < 0.05 else "not significant"
        print(f"  {h}d: n={len(fwd):,}, P(WIDENING-SPREAD/risk-off wins)={p_riskoff:.3f}, "
              f"p(vs 0.5)={res.p_value:.4f} [{sig}], "
              f"mean signed return={ret_res.point_estimate:+.6f} (p={ret_res.p_value:.4f})")


def main(symbol: str):
    print(f"Loading {symbol} 1-minute corpus...")
    m1 = load_range(symbol, "2019-01-01", "2025-12-31")
    daily = build_daily_ohlc(m1)
    print("Loading HY credit-spread history (read-only, sibling project)...")
    hy = load_hy_spread()
    print(f"  HY spread rows with valid change: {len(hy):,} ({hy['date'].min().date()} .. {hy['date'].max().date()})")
    print_diagnostics(daily, hy)

    events = build_events(daily, hy)
    print(f"Total causal HY-spread-lagged entry events: {len(events):,}")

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
