"""FXCM public 1-minute candles in the corpus shape (UTC index; columns open/high/low/close = bid, spread = ask - bid),
so engine.movements.detector.prepare and every study can use them unchanged (RESEARCH_RULES.md §18.2 second source).
Timestamp: UTC, month first (verified in FXE-8: aligned with Dukascopy at shift 0)."""
from __future__ import annotations

import gzip
from pathlib import Path

import pandas as pd

FXCM_DIR = Path(__file__).resolve().parent.parent / "data" / "second_source" / "fxcm"


def load_fxcm(symbol: str, start: str, end: str) -> pd.DataFrame:
    s = pd.Timestamp(start, tz="UTC"); e = pd.Timestamp(end, tz="UTC") + pd.Timedelta(days=1)
    files = []
    for y in range(s.year - 1, e.year + 1):      # week 1 of a year can start in the previous December
        files += sorted(FXCM_DIR.glob(f"{symbol.upper()}_{y}_w*.csv.gz"))
    if not files:
        raise FileNotFoundError(f"no FXCM files for {symbol} {start}..{end}")
    F = pd.concat([pd.read_csv(gzip.open(f)) for f in files], ignore_index=True)
    F["t"] = pd.to_datetime(F.DateTime, format="%m/%d/%Y %H:%M:%S.%f").dt.tz_localize("UTC")
    F = F.drop_duplicates("t").set_index("t").sort_index()
    F = F[(F.index >= s) & (F.index < e)]
    out = pd.DataFrame({"open": F.BidOpen, "high": F.BidHigh, "low": F.BidLow, "close": F.BidClose,
                        "spread": F.AskClose - F.BidClose}, index=F.index)
    out.index.name = "timestamp"
    return out
