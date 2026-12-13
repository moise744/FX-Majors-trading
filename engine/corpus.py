"""Corpus loading for the FX Advanced Intraday Edge Discovery Program.

Loads the compiled Dukascopy 1-minute CSVs (`downloader/data/processed/
<symbol>_m1_<year>.csv`) produced by `downloader/main.py` (RESEARCH_RULES.md
Sec 108's own declared data source). Each row is a BID-primary OHLC bar
plus a `spread` column (ask_close - bid_close on that bar), matching the
convention already verified working for a sibling program's own gold
corpus.

No lookahead: this module only reads already-closed historical bars.
Session/derived features belong in engine/features/, not here.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

DOWNLOADER_DATA_DIR = Path(__file__).resolve().parent.parent / "downloader" / "data" / "processed"


def load_range(symbol: str, start: str, end: str) -> pd.DataFrame:
    """Loads 1-minute bars for `symbol` between `start` and `end`
    (inclusive, 'YYYY-MM-DD' strings), from whichever per-year compiled
    CSVs are already on disk. Raises FileNotFoundError with a clear
    message if a needed year has not been downloaded/compiled yet."""
    symbol = symbol.strip().upper()
    start_ts = pd.Timestamp(start, tz="UTC")
    end_exclusive = pd.Timestamp(end, tz="UTC") + pd.Timedelta(days=1)

    # Required year FILES are determined by the actual requested end date's own year, not the
    # exclusive boundary above (which would spuriously demand a following year's file that is
    # never actually needed once the mask below excludes it).
    years = range(start_ts.year, pd.Timestamp(end, tz="UTC").year + 1)
    frames = []
    missing = []
    for year in years:
        path = DOWNLOADER_DATA_DIR / f"{symbol.lower()}_m1_{year}.csv"
        if not path.exists():
            missing.append(str(path))
            continue
        df = pd.read_csv(path, parse_dates=["timestamp"])
        frames.append(df)

    if not frames:
        raise FileNotFoundError(
            f"No compiled data found for {symbol} in {start}..{end}. "
            f"Missing: {missing}. Run: python downloader/main.py all --symbol {symbol} "
            f"--start {start} --end {end} --price-type bid --price-type ask"
        )
    if missing:
        raise FileNotFoundError(
            f"Partial coverage for {symbol} in {start}..{end} -- missing year file(s): {missing}. "
            "Refusing to silently return an incomplete range; download the missing year(s) first."
        )

    full = pd.concat(frames, ignore_index=True).drop_duplicates(subset="timestamp").sort_values("timestamp")
    full = full.set_index("timestamp")
    mask = (full.index >= start_ts) & (full.index < end_exclusive)
    return full.loc[mask].copy()


def drop_flat_bars(df: pd.DataFrame) -> pd.DataFrame:
    """Removes zero-volume 'flat' bars (no genuine tick that minute --
    Dukascopy forward-fills the last known price). These are real,
    documented artifacts of thin off-hours liquidity (weekend edges,
    very early Asian-session minutes), not a data error -- but most
    constructions should exclude them explicitly rather than silently
    let a flat bar masquerade as a zero-return, zero-range observation."""
    return df[df["volume"] > 0].copy()
