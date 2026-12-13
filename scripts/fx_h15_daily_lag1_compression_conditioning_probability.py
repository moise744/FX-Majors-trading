"""FX_H15 -- does volatility compression/expansion (the FX_H5-style
persistence classifier, adapted to daily resolution) discriminate the
already-tested daily lag-1 return continuation tendency (FX_H9,
unconditioned NULL on both pairs)?

Genuinely fresh combination -- pursues the open idea explicitly flagged
at the close of FX_H5-transfer: "does this classifier discriminate
anything about DIRECTION when paired with an independently-motivated
directional construction." Not a rescue of FX_H9's own already-NULL
classification (Sec 59/71) -- this asks a genuinely new, independently
-motivated question (does yesterday's own range REGIME change the
already-tested lag-1 relationship), with both regimes reported in full
regardless of outcome.

Reuses FX_H12's own daily-OHLC construction and FX_H9's own daily
lag-1-direction construction verbatim -- no new date/session-boundary
arithmetic, so no new synthetic boundary test is required.

Mechanism, both tested equally (Sec 45, name the loser): a COMPRESSED
prior day (thin, low-conviction trading) is hypothesized to carry LESS
genuine directional information forward (weaker or no continuation, or
even a reversal, once real participation returns) vs. an EXPANDED prior
day (a genuine, information-driven move, more likely to carry forward)
-- stated as a falsifiable prediction BEFORE any result is seen, not
assumed correct.

Primary output: for each regime (compressed / expanded, terciled within
each block), P(today's return continues yesterday's own direction)
tested against a null of 0.5 via block-bootstrap on the centered binary
match indicator.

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
RANGE_ZSCORE_WINDOW = 20


def build_daily(m1: pd.DataFrame) -> pd.DataFrame:
    daily = build_daily_ohlc(m1)
    daily["range"] = daily["high"] - daily["low"]
    # causal: yesterday's own range regime, relative to a trailing window shifted so the
    # window computing the z-score never includes the day whose own regime is being labeled
    roll_mean = daily["range"].shift(1).rolling(RANGE_ZSCORE_WINDOW).mean()
    roll_std = daily["range"].shift(1).rolling(RANGE_ZSCORE_WINDOW).std()
    daily["range_z"] = (daily["range"] - roll_mean) / roll_std

    daily["day_ret"] = np.log(daily["close"] / daily["open"])
    daily = daily[daily["day_ret"] != 0]
    daily["prior_direction"] = np.sign(daily["day_ret"]).shift(1)
    daily["prior_range_z"] = daily["range_z"].shift(1)  # yesterday's own regime
    daily["match"] = (np.sign(daily["day_ret"]) == daily["prior_direction"]).astype(int)
    return daily.dropna(subset=["prior_direction", "prior_range_z"])


def run_block(daily: pd.DataFrame, start: str, end: str, label: str):
    print(f"\n{'=' * 90}\n{label}\n{'=' * 90}")
    block = daily[(daily.index >= pd.Timestamp(start)) & (daily.index <= pd.Timestamp(end))]
    if len(block) < 45:
        print("  too few obs, skipping")
        return
    lo = block["prior_range_z"].quantile(1 / 3)
    hi = block["prior_range_z"].quantile(2 / 3)
    compressed = block[block["prior_range_z"] <= lo]
    expanded = block[block["prior_range_z"] >= hi]

    for name, sub in [("COMPRESSED (yesterday)", compressed), ("EXPANDED (yesterday)", expanded)]:
        centered_match = (sub["match"] - 0.5).tolist()
        res = block_bootstrap_mean(centered_match, block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
        p_cont = res.point_estimate + 0.5
        sig = "SIGNIFICANT" if res.p_value < 0.05 else "not significant"
        print(f"  {name}: n={len(sub):,}, P(continuation)={p_cont:.3f}, "
              f"p(vs 0.5)={res.p_value:.4f} [{sig}]")


def main(symbol: str):
    print(f"Loading {symbol} 1-minute corpus (2019-2025)...")
    m1 = load_range(symbol, "2019-01-01", "2025-12-31")
    daily = build_daily(m1)
    print(f"Total usable trading days: {len(daily):,}")

    run_block(daily, DEV_START, DEV_END, f"DEVELOPMENT block ({DEV_START}..{DEV_END}) -- {symbol}")
    run_block(daily, VAL_START, VAL_END, f"VALIDATION block ({VAL_START}..{VAL_END}) -- {symbol}")

    print(f"\n{'=' * 90}\nDiscovery-phase conclusion (not a formal hypothesis; no variant budget consumed)")
    print("=" * 90)


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--symbol", default="EURUSD")
    args = p.parse_args()
    main(args.symbol)
