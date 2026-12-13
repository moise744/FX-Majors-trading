"""FX_H29 -- EUR/USD and GBP/USD: does the prior trading day's own
Dollar Index (DXY) change predict the following 1/3/5-trading-day
direction of EUR/USD and GBP/USD?

Genuinely fresh mechanism family and second data source used under
RESEARCH_RULES.md v1.3's own Sec 0.5 philosophy (after FX_H27/FX_H28's own COT
positioning screens) -- DXY is a real-time, continuously-traded broad
-dollar index, not a lagged survey/report, so its own causal-timing
question is materially different from (and simpler than) COT's own
publish-lag problem: the only discipline required is a strict LAG (use
yesterday's already-closed DXY change to predict tomorrow's FX return,
never same-day), since a same-day DXY-vs-EUR/USD relationship would be
substantially mechanical/simultaneous (DXY's own largest single
component weight is EUR, ~57.6%) rather than a genuine LEADING signal.

**Data source, `OHLC+DXY`**: ICE Dollar Index daily close, read-only
reused from the sibling MNQ/XAU-USD program's own already-downloaded
corpus (`C:\\Users\\USER\\Desktop\\MNQ-Futures-trading\\data\\dxy\\
dxy_daily_full_history.csv`, 2007-2026-08 coverage) -- an engineering
-judgment reuse (RESEARCH_RULES.md Sec 106.3), never treated as evidence for
this program until independently tested here.

**Causal-availability determination (Sec 0.5.6)**: DXY's own daily
close is a genuine end-of-trading-day market price (no publication lag
of the CFTC-report kind) -- merged onto each FX daily bar by its own
calendar date via a backward as-of join (the most recent DXY close known
strictly before or on that FX day), then the tested forward FX return
window begins at the FOLLOWING FX trading day's own close, never the
same day as the DXY reading used -- a deliberate one-full-day buffer
against any residual intraday timing mismatch between DXY's own
America/New_York close and this project's own UTC-calendar-day FX bars.

Mechanism, both tested equally (Sec 45, name the loser): MECHANICAL
-TRANSMISSION/CONTINUATION (a genuine broad-dollar move continues to be
priced into individual USD pairs with a short lag as slower participants
catch up) vs. CONTRARIAN/ALREADY-PRICED-IN (DXY and EUR/USD trade in the
same global market at the same time; any genuine information is already
reflected same-day, and a lagged relationship would only appear if
yesterday's move was an overreaction the market then partially corrects)
-- direction not assumed in advance. A rising DXY (dollar strength)
mechanically implies EUR/USD and GBP/USD weakness in the SAME direction
as DXY's own move for the continuation account -- i.e., the predicted
FX direction is the NEGATIVE of the DXY return's own sign.

Primary output: P(the forward N-trading-day FX return matches the
negative of yesterday's DXY return's own sign, i.e. the continuation
account) tested against a null of 0.5 via block-bootstrap on the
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
BLOCK_SIZE = 5
FORWARD_TRADING_DAYS = [1, 3, 5]
DXY_PATH = Path(r"C:\Users\USER\Desktop\MNQ-Futures-trading\data\dxy\dxy_daily_full_history.csv")


def load_dxy() -> pd.DataFrame:
    df = pd.read_csv(DXY_PATH, parse_dates=["date"])
    df["date"] = pd.to_datetime(df["date"], utc=True).dt.tz_convert(None).dt.normalize()
    df = df.drop_duplicates(subset="date").sort_values("date").reset_index(drop=True)
    df["dxy_ret"] = np.log(df["dxy_close"] / df["dxy_close"].shift(1))
    return df.dropna(subset=["dxy_ret"])


def build_events(daily: pd.DataFrame, dxy: pd.DataFrame) -> pd.DataFrame:
    """Attaches, to each FX trading day, the DXY return from the most
    recently completed DXY trading day strictly on or before it (backward
    as-of join -- no lookahead); the tested forward-return window then
    begins at the NEXT FX trading day (index position + 1), never the
    same day as the DXY reading used, as a deliberate causal-safety
    buffer beyond the bare-minimum backward join."""
    fx_dates = pd.DataFrame({"fx_date": daily.index})
    merged = pd.merge_asof(
        fx_dates.sort_values("fx_date"), dxy[["date", "dxy_ret"]].sort_values("date"),
        left_on="fx_date", right_on="date", direction="backward",
    ).set_index("fx_date")
    merged = merged.dropna(subset=["dxy_ret"])

    closes = daily["close"].to_numpy()
    n = len(daily)
    date_to_pos = {d: i for i, d in enumerate(daily.index)}

    rows = []
    for fx_date, r in merged.iterrows():
        pos = date_to_pos[fx_date]
        entry_pos = pos + 1  # the FOLLOWING FX trading day -- never the same day as the DXY reading
        if entry_pos >= n:
            continue
        rec = {"entry_date": daily.index[entry_pos], "dxy_ret": r["dxy_ret"]}
        for h in FORWARD_TRADING_DAYS:
            fwd_pos = entry_pos + h
            rec[f"fwd_{h}d"] = np.log(closes[fwd_pos] / closes[entry_pos]) if fwd_pos < n else np.nan
        rows.append(rec)

    events = pd.DataFrame(rows).drop_duplicates(subset="entry_date").set_index("entry_date")
    events.index = pd.to_datetime(events.index)
    return events.sort_index()


def run_block(events: pd.DataFrame, start: str, end: str, label: str):
    print(f"\n{'=' * 90}\n{label}\n{'=' * 90}")
    block = events[(events.index >= pd.Timestamp(start)) & (events.index <= pd.Timestamp(end))]
    print(f"  n days: {len(block):,}")
    if len(block) < 60:
        print("  too few obs, skipping")
        return

    for h in FORWARD_TRADING_DAYS:
        fwd = block[f"fwd_{h}d"].dropna()
        sub = block.loc[fwd.index]
        continuation_signed = fwd * (-np.sign(sub["dxy_ret"]))  # predicted direction = negative of DXY's own sign
        match = (continuation_signed > 0).astype(int)
        centered_match = (match - 0.5).tolist()
        res = block_bootstrap_mean(centered_match, block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
        p_continuation = res.point_estimate + 0.5
        ret_res = block_bootstrap_mean(continuation_signed.tolist(), block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
        sig = "SIGNIFICANT" if res.p_value < 0.05 else "not significant"
        print(f"  {h}d: n={len(fwd):,}, P(continuation wins)={p_continuation:.3f}, "
              f"p(vs 0.5)={res.p_value:.4f} [{sig}], "
              f"mean signed continuation return={ret_res.point_estimate:+.6f} (p={ret_res.p_value:.4f})")


def main(symbol: str):
    print(f"Loading {symbol} 1-minute corpus (2019-2025)...")
    m1 = load_range(symbol, "2019-01-01", "2025-12-31")
    daily = build_daily_ohlc(m1)
    print("Loading DXY daily history (read-only, sibling project)...")
    dxy = load_dxy()
    print(f"  DXY rows with valid return: {len(dxy):,} ({dxy['date'].min().date()} .. {dxy['date'].max().date()})")

    events = build_events(daily, dxy)
    print(f"Total causal DXY-lagged entry events: {len(events):,}")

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
