"""FX_H33 -- EUR/USD and GBP/USD: does the prior trading day's own
change in the US 2-Year Treasury yield (DGS2 -- the market's own
clearest short-end proxy for near-term Fed policy expectations) predict
the following 1/3/5-trading-day direction of EUR/USD and GBP/USD?

Genuinely fresh mechanism and sixth new data source under RESEARCH_RULES.md
v1.3's own Sec 0.5 philosophy. Distinct from FX_H29 (lagged DXY change,
a broad realized-price proxy) -- DGS2 is a short-end RATE, the single
cleanest available proxy in this environment for near-term Fed policy
-expectation repricing specifically (as opposed to DXY's own broader,
already-realized dollar-price move, or VIX's own risk-appetite proxy).
This is also the closest this project can currently get to a genuine
interest-rate-differential mechanism (Sec 0.5's own explicitly-named
family) given the disclosed, still-unresolved gap that no Eurozone or
UK sovereign-yield series exists anywhere in this environment (RESEARCH_RULES.md
Sec 108) -- this screen deliberately tests only the USD-SIDE leg alone,
explicitly NOT presented as a genuine rate differential.

**Data source, `OHLC+rates`**: US 2-Year Treasury Constant Maturity
Rate, daily, read-only reused from the sibling MNQ/XAU-USD program's own
already-downloaded corpus (`C:\\Users\\USER\\Desktop\\MNQ-Futures-trading
\\data\\external_macro\\fred_dgs2.csv`, FRED series, back to 1976) -- an
engineering-judgment reuse (RESEARCH_RULES.md Sec 106.3), never treated as
evidence for this program until independently tested here.

**Causal-availability determination (Sec 0.5.6)**: DGS2 is a genuine
end-of-trading-day market rate (US Treasury market close, no
CFTC-style publication lag) -- merged onto each FX day by a backward
as-of join on calendar date, with the tested forward FX-return window
deliberately beginning at the FOLLOWING FX trading day, never the same
day as the DGS2 reading used -- identical discipline to FX_H29's own
already-verified DXY construction.

Mechanism, both tested equally (Sec 45, name the loser): HAWKISH
-REPRICING/CONTINUATION (a rising 2Y yield reflects a genuine, still
-unfolding repricing of near-term Fed policy expectations that continues
to be priced into USD pairs with a short lag, favoring EUR/USD and
GBP/USD WEAKNESS following a 2Y yield INCREASE) vs. ALREADY-PRICED-IN/
CONTRARIAN (rates and FX trade in the same global market at the same
time; a lagged relationship would only appear as an overreaction now
correcting). Predicted continuation direction = the negative of DGS2's
own lagged change sign.

Primary output: P(the forward N-trading-day FX return matches the
negative of yesterday's DGS2 change's own sign, i.e. the continuation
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
DGS2_PATH = Path(r"C:\Users\USER\Desktop\MNQ-Futures-trading\data\external_macro\fred_dgs2.csv")


def load_dgs2() -> pd.DataFrame:
    df = pd.read_csv(DGS2_PATH, parse_dates=["observation_date"])
    df = df.rename(columns={"observation_date": "date"})
    df = df.dropna(subset=["DGS2"]).drop_duplicates(subset="date").sort_values("date").reset_index(drop=True)
    df["dgs2_chg"] = df["DGS2"].diff()  # daily change in percentage points
    return df.dropna(subset=["dgs2_chg"])


def build_events(daily: pd.DataFrame, dgs2: pd.DataFrame) -> pd.DataFrame:
    """Identical causal-safety pattern to FX_H29's own DXY construction:
    backward as-of join by calendar date, entry at the FOLLOWING FX
    trading day, never the same day as the rate reading used."""
    fx_dates = pd.DataFrame({"fx_date": daily.index})
    merged = pd.merge_asof(
        fx_dates.sort_values("fx_date"), dgs2[["date", "dgs2_chg"]].sort_values("date"),
        left_on="fx_date", right_on="date", direction="backward",
    ).set_index("fx_date")
    merged = merged.sort_index().dropna(subset=["dgs2_chg"])

    closes = daily["close"].to_numpy()
    n = len(daily)
    date_to_pos = {d: i for i, d in enumerate(daily.index)}

    rows = []
    for fx_date, r in merged.iterrows():
        pos = date_to_pos[fx_date]
        entry_pos = pos + 1
        if entry_pos >= n:
            continue
        rec = {"entry_date": daily.index[entry_pos], "dgs2_chg": r["dgs2_chg"]}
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
        continuation_signed = fwd * (-np.sign(sub["dgs2_chg"]))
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
    print("Loading DGS2 daily history (read-only, sibling project)...")
    dgs2 = load_dgs2()
    print(f"  DGS2 rows with valid change: {len(dgs2):,} ({dgs2['date'].min().date()} .. {dgs2['date'].max().date()})")

    events = build_events(daily, dgs2)
    print(f"Total causal DGS2-lagged entry events: {len(events):,}")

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
