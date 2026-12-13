"""Daily mid OHLC per FX day (17:00 New York close) for the daily-bar studies (FXI-34, FXI-35), with the inputs the
engine.trend_pyramid simulator needs: N = ATR20, hs = half spread at the close (log fraction; the 6 FX days 2015-2020
with no ask at all use the previous day's spread), carry arrays (policy-rate differential minus a retail markup)."""
from __future__ import annotations

import os
from pathlib import Path

import numpy as np
import pandas as pd

from engine.corpus import load_range as _load_duk
from engine.gold_corpus import load_gold
from engine.movements import detector as D

ROOT = Path(__file__).resolve().parents[1]
# (base, quote, commission bp per round trip at $7/lot)
INST = {"EURUSD": ("EUR", "USD", 0.61), "USDJPY": ("USD", "JPY", 0.70), "GBPUSD": ("GBP", "USD", 0.52), "AUDUSD": ("AUD", "USD", 0.93),
        "USDCAD": ("USD", "CAD", 0.70), "USDCHF": ("USD", "CHF", 0.70), "NZDUSD": ("NZD", "USD", 1.08), "XAUUSD": ("XAU", "USD", None)}
_RATES = None


def daily(inst: str, start: str, end: str, src: str = "dukascopy") -> pd.DataFrame | None:
    if inst == "XAUUSD":
        if src == "fxcm":
            return None
        b = load_gold(start, end)
    elif src == "fxcm":
        from engine.second_source import load_fxcm
        b = load_fxcm(inst, start, end)
    else:
        b = _load_duk(inst, start, end)
    b = b[~b.index.duplicated()]
    assert b.index.max() < pd.Timestamp(end, tz="UTC") + pd.Timedelta(days=1)
    v = D.prepare(b); v = v[v.valid].copy()
    v["mh"] = v.high + v.spread / 2; v["ml"] = v.low + v.spread / 2
    g = v.groupby("fxday")
    x = pd.DataFrame({"o": g.mid.first(), "h": g.mh.max(), "l": g.ml.min(), "c": g.mid.last(), "sp": g.spread.last()})
    x.index = pd.to_datetime(x.index)
    x["h"] = x[["h", "o", "c"]].max(axis=1); x["l"] = x[["l", "o", "c"]].min(axis=1)
    pc = x.c.shift(1)
    x["tr"] = pd.concat([x.h - x.l, (x.h - pc).abs(), (x.l - pc).abs()], axis=1).max(axis=1)
    x["N"] = x.tr.rolling(20, min_periods=20).mean()
    x["hs"] = x.sp.ffill() / 2 / x.c
    return x


def costs(inst: str, x: pd.DataFrame, markup: float = 0.01):
    global _RATES
    if _RATES is None:
        _RATES = pd.read_csv(ROOT / "data/macro_fundamental/policy_rates_v6.csv", parse_dates=["date"]).set_index("date").ffill()
        _RATES["XAU"] = 0.0
    bse, quo, cbp = INST[inst]
    r = _RATES.reindex(x.index, method="ffill")
    gap = x.index.to_series().diff().dt.days.fillna(1).values
    diff = (r[bse] - r[quo]).values / 100 / 365 * gap
    cl, cs = diff - markup / 365 * gap, -diff - markup / 365 * gap
    comm = (cbp / 1e4) if cbp is not None else float(0.07 / x.c.median())
    return cl, cs, comm
