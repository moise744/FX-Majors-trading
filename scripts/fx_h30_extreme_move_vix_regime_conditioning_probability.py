"""FX_H30 -- EUR/USD and GBP/USD: does the prior day's own VIX level
(equity-market risk appetite/fear) discriminate the already-established
extreme-15-minute-move REVERSAL tendency (FX_H2/FX_H3/FX_H26 -- a real,
decisive, cross-pair, spread-regime-independent gross reversal effect,
already REJECTED as tradable net of realistic cost at FX_H3/FX_H26)?

Genuinely fresh, economically motivated interaction (RESEARCH_RULES.md Sec
0.5.11 -- not a blind regime split): a broad risk-off backdrop (elevated
VIX) plausibly reflects thinner, more fragile liquidity and more
forced/urgent flow generally, which could make an already-established
reversal mechanism EITHER stronger (more genuine overshoot to fade) or
weaker (a genuine, still-unfolding risk-driven directional move that
should NOT be faded) -- both accounts tested with equal seriousness, no
direction assumed in advance. Distinct from FX_H26's own spread
-regime conditioning of the identical base event population (spread
-regime discrimination was NULL there) and from FX_H15's own use of
FX-INTERNAL volatility compression/expansion to condition FX_H9's own
(unrelated, already-null) daily lag-1 continuation candidate -- this is
the first use of an EXTERNAL, cross-asset risk-appetite proxy on any
FX-Majors-trading candidate.

**Data source, `OHLC+VIX`**: CBOE Volatility Index (VIX) daily close,
read-only reused from the sibling MNQ/XAU-USD program's own already
-downloaded corpus (`C:\\Users\\USER\\Desktop\\MNQ-Futures-trading\\data\\
external_macro\\fred_vixcls.csv`, FRED series, back to 1990) -- an
engineering-judgment reuse (RESEARCH_RULES.md Sec 106.3), never treated as
evidence for this program until independently tested here.

**Causal-availability determination (Sec 0.5.6)**: VIX's own daily
close reflects the US cash-equity session close (~4:15pm ET) -- using
"today's" VIX close to condition an FX event occurring earlier the SAME
UTC calendar day (e.g. during the Asian or early European session) would
be a straightforward lookahead bug, since that VIX value would not yet
exist. This script therefore attaches, to every FX bar on calendar day
D, the VIX close from the most recently completed VIX trading day
STRICTLY BEFORE D (`effective_date = vix_date + 1 calendar day`, then a
backward as-of join on the FX bar's own calendar date) -- i.e., always
at least one full calendar day of lag, never same-day.

Mechanism, both tested equally (Sec 45, name the loser): HIGH-VIX
-STRONGER-FADE (elevated risk aversion produces more overshoot-driven,
climactic moves that mean-revert once panic-driven flow exhausts) vs.
HIGH-VIX-WEAKER-FADE/GENUINE-MOVE (elevated risk aversion reflects a
real, still-unfolding directional repricing that should NOT be faded,
so the reversal tendency should concentrate in the CALM/LOW-VIX regime
instead, where an extreme move is more likely to be a genuine local
overreaction rather than part of a larger risk-driven trend).

Primary output: for each within-block VIX-level regime (median split),
P(the fade -- i.e. the reversal of the extreme move's own direction --
wins over the forward 15/30/60-minute horizon) tested against a null of
0.5 via block-bootstrap on the centered binary match indicator. Mean
signed fade return reported alongside as effect-size context.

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
from fx_h2_extreme_move_volume_confirmation import BLOCK_SIZE, EXTREME_DECILE, FORWARD_HORIZONS_MIN, build_signal

VIX_PATH = Path(r"C:\Users\USER\Desktop\MNQ-Futures-trading\data\external_macro\fred_vixcls.csv")


def load_vix() -> pd.DataFrame:
    df = pd.read_csv(VIX_PATH, parse_dates=["observation_date"])
    df = df.rename(columns={"observation_date": "vix_date"}).dropna(subset=["VIXCLS"])
    df = df.drop_duplicates(subset="vix_date").sort_values("vix_date").reset_index(drop=True)
    # earliest date the VIX close is genuinely knowable -- one full calendar day after its own trading date
    df["effective_date"] = df["vix_date"] + pd.Timedelta(days=1)
    return df


def attach_vix(bars: pd.DataFrame, vix: pd.DataFrame) -> pd.DataFrame:
    """Attaches the causal VIX reading to every bar via a backward as-of
    join on calendar date. **A real bug caught and fixed here before
    trusting any result**: `merge_asof` requires its LEFT key sorted, so
    an intermediate sort by `bar_date` is unavoidable -- but pandas'
    default `sort_values` is NOT stable (quicksort), so many 15-minute
    bars sharing the same calendar date could be silently reordered
    WITHIN that day, scrambling true timestamp order. Since every
    downstream forward-return calculation in this script uses `.shift()`
    (a POSITIONAL, row-order operation, not a label-based one), that
    scrambled order would silently corrupt every forward-return lookup --
    exactly the kind of boundary bug this project's own FX_H1 lesson
    exists to catch. Fixed by explicitly re-sorting back to true
    chronological order (`sort_index()` on the original timestamp index)
    immediately after the merge, before any forward-return arithmetic."""
    bars = bars.copy()
    original_index_name = bars.index.name or "index"
    bars["bar_date"] = pd.to_datetime(bars.index.date)
    merged = pd.merge_asof(
        bars.reset_index().sort_values("bar_date", kind="stable"),
        vix[["effective_date", "VIXCLS"]].sort_values("effective_date"),
        left_on="bar_date", right_on="effective_date", direction="backward",
    ).set_index(original_index_name)
    merged = merged.sort_index()  # restore true chronological order -- see docstring above
    return merged


def run_block(bars: pd.DataFrame, start: str, end: str, label: str):
    print(f"\n{'=' * 90}\n{label}\n{'=' * 90}")
    block = bars[(bars.index >= pd.Timestamp(start, tz="UTC")) & (bars.index <= pd.Timestamp(end, tz="UTC"))]
    valid = block.dropna(subset=["ret_z", "VIXCLS"])
    threshold = valid["ret_z"].abs().quantile(EXTREME_DECILE)
    events = valid[(valid["ret_z"].abs() >= threshold) & (valid["direction"] != 0)]
    if len(events) < 60:
        print("  too few events, skipping")
        return

    median_vix = events["VIXCLS"].median()
    low_vix = events[events["VIXCLS"] <= median_vix]
    high_vix = events[events["VIXCLS"] > median_vix]

    log_close = np.log(block["close"])
    for name, sub in [("LOW-VIX regime", low_vix), ("HIGH-VIX regime", high_vix)]:
        print(f"\n  {name}: n={len(sub):,} (median VIX split at {median_vix:.2f})")
        for h in FORWARD_HORIZONS_MIN:
            n_bars = h // 15
            fwd = log_close.shift(-n_bars) - log_close
            sub_fwd = fwd.reindex(sub.index).dropna()
            e = sub.loc[sub_fwd.index]
            fade_signed = sub_fwd * e["direction"] * -1  # fade = reversal of the extreme move's own direction
            match = (fade_signed > 0).astype(int)
            centered_match = (match - 0.5).tolist()
            res = block_bootstrap_mean(centered_match, block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
            p_fade = res.point_estimate + 0.5
            ret_res = block_bootstrap_mean(fade_signed.tolist(), block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
            sig = "SIGNIFICANT" if res.p_value < 0.05 else "not significant"
            print(f"    {h}m: n={len(sub_fwd):,}, P(fade wins)={p_fade:.3f}, "
                  f"p(vs 0.5)={res.p_value:.4f} [{sig}], "
                  f"mean signed fade return={ret_res.point_estimate:+.6f} (p={ret_res.p_value:.4f})")


def main(symbol: str):
    print(f"Loading {symbol} 1-minute corpus (2019-2025)...")
    m1 = load_range(symbol, "2019-01-01", "2025-12-31")
    bars = build_signal(m1)
    print("Loading VIX daily history (read-only, sibling project)...")
    vix = load_vix()
    print(f"  VIX rows: {len(vix):,} ({vix['vix_date'].min().date()} .. {vix['vix_date'].max().date()})")
    bars = attach_vix(bars, vix)

    run_block(bars, "2019-01-01", "2022-12-31", f"DEVELOPMENT block -- {symbol}")
    run_block(bars, "2023-01-01", "2025-12-31", f"VALIDATION block -- {symbol}")

    print(f"\n{'=' * 90}\nDiscovery-phase conclusion (not a formal hypothesis; no variant budget consumed)")
    print("=" * 90)


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--symbol", default="EURUSD")
    args = p.parse_args()
    main(args.symbol)
