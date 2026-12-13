"""Gold (XAU/USD) 1-minute Dukascopy bars in the FX corpus shape (UTC index; open/high/low/close = bid; spread), so
engine.movements.detector.prepare and the studies use it unchanged. Validated: RESEARCH_RULES.md 6.53."""
from pathlib import Path

import pandas as pd

GOLD_DIR = Path(__file__).resolve().parents[2] / "MNQ-Futures-trading" / "xauusd-dukascopy-downloader" / "data" / "processed"


def load_gold(start: str, end: str) -> pd.DataFrame:
    s, e = pd.Timestamp(start, tz="UTC"), pd.Timestamp(end, tz="UTC") + pd.Timedelta(days=1)
    F = []
    for y in range(s.year, e.year + 1):
        p = GOLD_DIR / f"xauusd_m1_{y}.parquet"
        if p.exists():
            F.append(pd.read_parquet(p))
    if not F:
        raise FileNotFoundError(f"no gold files for {start}..{end}")
    d = pd.concat(F, ignore_index=True)
    d["timestamp"] = pd.to_datetime(d.timestamp, utc=True)
    d = d.drop_duplicates("timestamp").set_index("timestamp").sort_index()
    return d[(d.index >= s) & (d.index < e)][["open", "high", "low", "close", "spread"]]


def load_metal(symbol: str, start: str, end: str) -> pd.DataFrame:
    """Same as load_gold for another Dukascopy metal file set, e.g. symbol='xagusd' (silver; validated RESEARCH_RULES.md 6.87)."""
    s, e = pd.Timestamp(start, tz="UTC"), pd.Timestamp(end, tz="UTC") + pd.Timedelta(days=1)
    F = [pd.read_parquet(p) for y in range(s.year, e.year + 1) if (p := GOLD_DIR / f"{symbol}_m1_{y}.parquet").exists()]
    if not F:
        raise FileNotFoundError(f"no {symbol} files for {start}..{end}")
    d = pd.concat(F, ignore_index=True)
    d["timestamp"] = pd.to_datetime(d.timestamp, utc=True)
    d = d.drop_duplicates("timestamp").set_index("timestamp").sort_index()
    return d[(d.index >= s) & (d.index < e)][["open", "high", "low", "close", "spread"]]
