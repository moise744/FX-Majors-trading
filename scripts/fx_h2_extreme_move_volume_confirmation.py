"""FX_H2 -- EUR/USD extreme short-term move, volume-confirmed vs.
unconfirmed: exhaustion vs. continuation. See reports/RESEARCH_LEDGER.md
for the full pre-registered mechanism, named-loser reasoning, and
falsification criterion. Discovery-phase screen (RESEARCH_RULES.md Sec 58),
budget-free.

Deliberately no session/timezone arithmetic at all (a single-pair,
single-timeframe, purely causal-rolling-window construction) -- chosen
to avoid the exact class of bug FX_H1 found (a session-date-boundary
lookahead), while that lesson is fresh.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
import pandas as pd

from engine.corpus import load_range
from engine.features.significance import block_bootstrap_mean

BAR_MINUTES = 15
ZSCORE_TRAILING_DAYS = 20
VOLUME_TRAILING_DAYS = 20
EXTREME_DECILE = 0.90
FORWARD_HORIZONS_MIN = [15, 30, 60]
BLOCK_SIZE = 20


def build_signal(m1: pd.DataFrame) -> pd.DataFrame:
    bars = m1.resample(f"{BAR_MINUTES}min", label="right", closed="left").agg(
        open=("open", "first"), high=("high", "max"), low=("low", "min"),
        close=("close", "last"), volume=("volume", "sum"),
    ).dropna(subset=["open"])

    bars["ret"] = np.log(bars["close"]) - np.log(bars["open"])
    n_bars_per_day = int(1440 / BAR_MINUTES)

    z_window = ZSCORE_TRAILING_DAYS * n_bars_per_day
    trailing_mean = bars["ret"].rolling(z_window, min_periods=z_window).mean().shift(1)
    trailing_std = bars["ret"].rolling(z_window, min_periods=z_window).std().shift(1)
    bars["ret_z"] = (bars["ret"] - trailing_mean) / trailing_std

    vol_window = VOLUME_TRAILING_DAYS * n_bars_per_day
    vol_trailing_mean = bars["volume"].rolling(vol_window, min_periods=vol_window).mean().shift(1)
    vol_trailing_std = bars["volume"].rolling(vol_window, min_periods=vol_window).std().shift(1)
    bars["volume_z"] = (bars["volume"] - vol_trailing_mean) / vol_trailing_std

    bars["direction"] = np.sign(bars["ret"])
    return bars


def run_block(bars: pd.DataFrame, start: str, end: str, label: str):
    print(f"\n{'=' * 90}\n{label}\n{'=' * 90}")
    block = bars[(bars.index >= pd.Timestamp(start, tz="UTC")) & (bars.index <= pd.Timestamp(end, tz="UTC"))]
    valid = block.dropna(subset=["ret_z", "volume_z"])
    threshold = valid["ret_z"].abs().quantile(EXTREME_DECILE)
    events = valid[(valid["ret_z"].abs() >= threshold) & (valid["direction"] != 0)]
    print(f"  n extreme-move events: {len(events):,}")

    vol_lo = events["volume_z"].quantile(1 / 3)
    vol_hi = events["volume_z"].quantile(2 / 3)

    log_close = np.log(block["close"])
    for name, mask in [("LOW volume", events["volume_z"] <= vol_lo),
                        ("MID volume", (events["volume_z"] > vol_lo) & (events["volume_z"] < vol_hi)),
                        ("HIGH volume", events["volume_z"] >= vol_hi)]:
        sub = events.loc[mask]
        print(f"  --- {name} (n={len(sub):,}) ---")
        for h_min in FORWARD_HORIZONS_MIN:
            h_bars = max(1, h_min // BAR_MINUTES)
            fwd = log_close.shift(-h_bars) - log_close
            sub_fwd = fwd.reindex(sub.index).dropna()
            e = sub.loc[sub_fwd.index]
            signed = sub_fwd * e["direction"]
            if len(signed) < 20:
                print(f"    horizon={h_min}m: too few obs, skipping")
                continue
            res = block_bootstrap_mean(signed.tolist(), block_size=BLOCK_SIZE, n_bootstrap=3000, seed=0)
            sig = "SIGNIFICANT" if res.p_value < 0.05 else "not significant"
            lean = "CONTINUATION" if res.point_estimate > 0 else "REVERSAL"
            print(f"    horizon={h_min}m: n={len(signed):,}, mean={res.point_estimate:+.6f}, "
                  f"p={res.p_value:.4f} [{sig}] ({lean}-leaning)")


def main(start: str, end: str, dev_end: str):
    print(f"Loading EUR/USD {start}..{end}...")
    m1 = load_range("EURUSD", start, end)
    print(f"  {len(m1):,} 1-minute bars loaded")
    bars = build_signal(m1)

    run_block(bars, start, dev_end, f"DEVELOPMENT block ({start}..{dev_end})")
    val_start = str(pd.Timestamp(dev_end) + pd.Timedelta(days=1))[:10]
    run_block(bars, val_start, end, f"VALIDATION block ({val_start}..{end})")

    print(f"\n{'=' * 90}\nDiscovery-phase conclusion (not a formal hypothesis; no variant budget consumed)")
    print("=" * 90)
    print("Volume-confirmed (continuation-favoring) and volume-unconfirmed (reversal-favoring)")
    print("accounts tested with equal seriousness (Sec 7/71) -- no assumption in advance.")


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--start", default="2019-01-01")
    p.add_argument("--end", default="2020-12-31")
    p.add_argument("--dev-end", default="2019-12-31")
    args = p.parse_args()
    main(args.start, args.end, args.dev_end)
