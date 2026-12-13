"""FX_H35 -- EUR/USD and GBP/USD: does an extreme INVERSION of the VIX
term structure (the 3-month-implied-vol/1-month-implied-vol ratio,
VXV/VIX, falling to an unusually low level -- front-month fear pricing
above medium-term fear pricing, the classic signature of an acute market
panic, e.g. Feb 2018 "Volmageddon," March 2020 COVID crash) predict a
USD-safe-haven flight (EUR/USD, GBP/USD weakness) or a subsequent relief
-rally (EUR/USD, GBP/USD strength, i.e. a mean-reversion account)?

Genuinely fresh mechanism and data construction under RESEARCH_RULES.md v1.3's
own Sec 0.5 philosophy: distinct from FX_H30 (which conditioned an
ALREADY-ESTABLISHED base reversal candidate on VIX's own LEVEL) -- this
is a standalone directional predictor using the term-structure's own
SHAPE (a relative, cross-maturity measure), not VIX's own absolute
level, mirroring the sibling MNQ/XAU-USD program's own VIX9D/VIX term
-structure screen (v20.12/v22.41, both NULL on MNQ) as an independently
-built, freshly-tested FX construction -- not assumed to transfer.

**Data source, `OHLC+VIX-term-structure`**: CBOE VIX (1-month-implied)
and VXV (3-month-implied "VIX3M") daily closes, both read-only reused
from the sibling MNQ/XAU-USD program's own already-downloaded corpus
(`C:\\Users\\USER\\Desktop\\MNQ-Futures-trading\\data\\external_macro\\
fred_vixcls.csv`, `fred_vxvcls.csv`, both FRED series) -- an engineering
-judgment reuse (Sec 106.3), never treated as evidence for this program
until independently tested here. VXV's own coverage (2007-12-04 onward)
is the binding constraint and fully spans this program's own standard
2019-2022/2023-2025 split -- no narrow-coverage caveat needed, unlike
several prior non-OHLC screens (FX_H32/FX_H34).

**Causal-availability determination (Sec 0.5.6)**: both VIX and VXV
close reflect the US cash-equity session close (~4:15pm ET) -- identical
timing to FX_H30's own already-verified VIX construction. Every FX
trading day is attached, via a backward as-of join, to the ratio
computed from the most recently completed VIX/VXV trading day STRICTLY
BEFORE that FX day (`effective_date = date + 1 calendar day`); the
tested forward FX-return window then begins at the FOLLOWING FX trading
day (entry_pos + 1), a deliberate one-day buffer beyond the bare
-minimum backward join, mirroring FX_H29/FX_H33's own established
discipline for lagged daily external series.

Mechanism, both tested equally (Sec 45, name the loser): STRESS/USD
-SAFE-HAVEN (an acute term-structure inversion reflects genuine,
still-unfolding panic-driven de-risking; the named loser is a carry
-trade-funded EUR/GBP-denominated long forced to unwind into USD as
funding conditions tighten, predicting EUR/USD, GBP/USD WEAKNESS) vs.
MEAN-REVERSION/RELIEF-RALLY (an inversion this extreme is, by
construction, an unusual and typically short-lived state; the panic
that produced it tends to fade faster than genuine information would
justify, and risk assets -- including EUR and GBP against the dollar --
often recover sharply once the acute stress passes, predicting EUR/USD,
GBP/USD STRENGTH).

Primary output: for the within-block bottom-decile (deepest inversion)
VXV/VIX-ratio event population, P(the forward N-trading-day FX return
matches the STRESS/safe-haven account, i.e. is NEGATIVE) tested against
a null of 0.5 via block-bootstrap on the centered binary match
indicator. Mean signed return reported alongside as effect-size context
-- a positive mean return favors the MEAN-REVERSION/relief-rally
account instead, read directly off the same sign convention.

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
EXTREME_DECILE = 0.10  # bottom decile = deepest inversion
VIX_PATH = Path(r"C:\Users\USER\Desktop\MNQ-Futures-trading\data\external_macro\fred_vixcls.csv")
VXV_PATH = Path(r"C:\Users\USER\Desktop\MNQ-Futures-trading\data\external_macro\fred_vxvcls.csv")


def load_term_structure() -> pd.DataFrame:
    vix = pd.read_csv(VIX_PATH, parse_dates=["observation_date"]).rename(
        columns={"observation_date": "date", "VIXCLS": "vix"})
    vxv = pd.read_csv(VXV_PATH, parse_dates=["observation_date"]).rename(
        columns={"observation_date": "date", "VXVCLS": "vxv"})
    df = pd.merge(vix, vxv, on="date", how="inner").dropna(subset=["vix", "vxv"])
    df = df.drop_duplicates(subset="date").sort_values("date").reset_index(drop=True)
    df["ratio"] = df["vxv"] / df["vix"]
    # earliest date this ratio is genuinely knowable -- one full calendar day after its own trading date
    df["effective_date"] = df["date"] + pd.Timedelta(days=1)
    return df


def build_events(daily: pd.DataFrame, term: pd.DataFrame) -> pd.DataFrame:
    """Attaches, to each FX trading day, the term-structure ratio from
    the most recently completed VIX/VXV trading day strictly before it
    (backward as-of join -- no lookahead); the tested forward-return
    window then begins at the NEXT FX trading day (index position + 1),
    never the same day as the reading used, mirroring FX_H29/FX_H33's
    own established one-day-buffer discipline for lagged daily series."""
    cols = ["ratio"] + [f"fwd_{h}d" for h in FORWARD_TRADING_DAYS]
    if len(term) == 0:
        # an empty external source must return a clean, properly-columned
        # empty result, not crash merge_asof on an untyped-empty-column
        # dtype mismatch -- the same discipline already applied on the
        # sibling Crypto-Majors-trading program's own build_events functions
        return pd.DataFrame(columns=cols, index=pd.DatetimeIndex([], name="entry_date"))
    fx_dates = pd.DataFrame({"fx_date": daily.index})
    merged = pd.merge_asof(
        fx_dates.sort_values("fx_date"), term[["effective_date", "ratio"]].sort_values("effective_date"),
        left_on="fx_date", right_on="effective_date", direction="backward",
    ).set_index("fx_date")
    merged = merged.dropna(subset=["ratio"])

    closes = daily["close"].to_numpy()
    n = len(daily)
    date_to_pos = {d: i for i, d in enumerate(daily.index)}

    rows = []
    for fx_date, r in merged.iterrows():
        pos = date_to_pos[fx_date]
        entry_pos = pos + 1  # the FOLLOWING FX trading day -- never the same day as the reading
        if entry_pos >= n:
            continue
        rec = {"entry_date": daily.index[entry_pos], "ratio": r["ratio"]}
        for h in FORWARD_TRADING_DAYS:
            fwd_pos = entry_pos + h
            rec[f"fwd_{h}d"] = np.log(closes[fwd_pos] / closes[entry_pos]) if fwd_pos < n else np.nan
        rows.append(rec)

    if not rows:
        cols = ["ratio"] + [f"fwd_{h}d" for h in FORWARD_TRADING_DAYS]
        return pd.DataFrame(columns=cols, index=pd.DatetimeIndex([], name="entry_date"))
    events = pd.DataFrame(rows).drop_duplicates(subset="entry_date").set_index("entry_date")
    events.index = pd.to_datetime(events.index)
    return events.sort_index()


def run_block(events: pd.DataFrame, start: str, end: str, label: str):
    print(f"\n{'=' * 90}\n{label}\n{'=' * 90}")
    block = events[(events.index >= pd.Timestamp(start)) & (events.index <= pd.Timestamp(end))]
    if len(block) < 60:
        print(f"  n={len(block)}, too few obs, skipping")
        return

    threshold = block["ratio"].quantile(EXTREME_DECILE)
    inverted = block[block["ratio"] <= threshold]
    print(f"  n days total={len(block):,}, inverted-decile events={len(inverted):,} "
          f"(ratio threshold={threshold:.3f})")

    for h in FORWARD_TRADING_DAYS:
        fwd = inverted[f"fwd_{h}d"].dropna()
        if len(fwd) < 20:
            print(f"    {h}d: too few obs, skipping")
            continue
        # STRESS/safe-haven account predicts a NEGATIVE forward return
        match = (fwd < 0).astype(int)
        centered_match = (match - 0.5).tolist()
        res = block_bootstrap_mean(centered_match, block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
        p_stress = res.point_estimate + 0.5
        ret_res = block_bootstrap_mean(fwd.tolist(), block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
        sig = "SIGNIFICANT" if res.p_value < 0.05 else "not significant"
        print(f"    {h}d: n={len(fwd):,}, P(STRESS/safe-haven account wins)={p_stress:.3f}, "
              f"p(vs 0.5)={res.p_value:.4f} [{sig}], "
              f"mean signed fwd return={ret_res.point_estimate:+.6f} (p={ret_res.p_value:.4f}) "
              f"[positive favors MEAN-REVERSION/relief-rally]")


def main(symbol: str):
    print(f"Loading {symbol} 1-minute corpus (2019-2025)...")
    m1 = load_range(symbol, "2019-01-01", "2025-12-31")
    daily = build_daily_ohlc(m1)
    print("Loading VIX/VXV term-structure history (read-only, sibling project)...")
    term = load_term_structure()
    print(f"  term-structure rows: {len(term):,} ({term['date'].min().date()} .. {term['date'].max().date()}), "
          f"ratio mean={term['ratio'].mean():.3f}, min={term['ratio'].min():.3f}, max={term['ratio'].max():.3f}")

    events = build_events(daily, term)
    print(f"Total causal term-structure-lagged entry events: {len(events):,}")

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
