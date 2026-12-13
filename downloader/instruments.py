"""
instruments.py
==============
Instrument metadata for the Dukascopy public data feed.

Each instrument on Dukascopy's feed has:

  * a **decimal factor** -- the integer divisor needed to turn the raw
    integers stored in the binary files into real prices. This is NOT the
    same for every instrument: standard FX majors use 100000 (5 decimal
    places), while JPY pairs, metals, and CFDs use 1000 (3 decimal
    places). Getting this wrong silently produces prices that are off by
    a factor of 100, which is the single most common bug in hand-rolled
    Dukascopy downloaders.

  * **availability start dates**, which differ per timeframe. Notably,
    XAU/USD daily candles reach back to 1999 but *minute* candles (what
    this project downloads) only start on 2003-05-05.

The values below were taken from Dukascopy's own published instrument
metadata (as bundled in the reference `dukascopy-node` client), not
guessed.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Dict


@dataclass(frozen=True)
class Instrument:
    """
    Metadata describing a single Dukascopy instrument.

    Attributes
    ----------
    code:
        The symbol code used in Dukascopy feed URLs, e.g. "XAUUSD".
    name:
        Human-readable name, e.g. "XAU/USD".
    description:
        Longer description, e.g. "Spot gold".
    decimal_factor:
        Divisor applied to the raw integer prices in the binary files to
        recover real prices. 1000 for XAU/USD.
    minute_candles_start:
        First UTC date for which 1-minute candle data exists.
    tick_start:
        First UTC date for which tick data exists.
    """

    code: str
    name: str
    description: str
    decimal_factor: int
    minute_candles_start: date
    tick_start: date


# Instruments this project knows about. XAU/USD is the default and the
# reason this project exists; the others are included because they are
# commonly requested alongside gold and cost nothing to support.
INSTRUMENTS: Dict[str, Instrument] = {
    "XAUUSD": Instrument(
        code="XAUUSD",
        name="XAU/USD",
        description="Spot gold",
        decimal_factor=1000,
        minute_candles_start=date(2003, 5, 5),
        tick_start=date(2003, 5, 5),
    ),
    "XAGUSD": Instrument(
        code="XAGUSD",
        name="XAG/USD",
        description="Spot silver",
        decimal_factor=1000,
        minute_candles_start=date(2003, 5, 5),
        tick_start=date(2003, 5, 5),
    ),
    "EURUSD": Instrument(
        code="EURUSD",
        name="EUR/USD",
        description="Euro vs US Dollar",
        decimal_factor=100000,
        minute_candles_start=date(2003, 5, 5),
        tick_start=date(2003, 5, 5),
    ),
    "GBPUSD": Instrument(
        code="GBPUSD",
        name="GBP/USD",
        description="British Pound vs US Dollar",
        decimal_factor=100000,
        minute_candles_start=date(2003, 5, 5),
        tick_start=date(2003, 5, 5),
    ),
    "USDJPY": Instrument(
        code="USDJPY",
        name="USD/JPY",
        description="US Dollar vs Japanese Yen",
        decimal_factor=1000,
        minute_candles_start=date(2003, 5, 5),
        tick_start=date(2003, 5, 5),
    ),
    "AUDUSD": Instrument(
        code="AUDUSD",
        name="AUD/USD",
        description="Australian Dollar vs US Dollar",
        decimal_factor=100000,
        minute_candles_start=date(2003, 5, 5),
        tick_start=date(2003, 5, 5),
    ),
    "USDCAD": Instrument(
        code="USDCAD",
        name="USD/CAD",
        description="US Dollar vs Canadian Dollar",
        decimal_factor=100000,
        minute_candles_start=date(2003, 5, 5),
        tick_start=date(2003, 5, 5),
    ),
    "USDCHF": Instrument(
        code="USDCHF",
        name="USD/CHF",
        description="US Dollar vs Swiss Franc",
        decimal_factor=100000,
        minute_candles_start=date(2003, 5, 5),
        tick_start=date(2003, 5, 5),
    ),
    "NZDUSD": Instrument(
        code="NZDUSD",
        name="NZD/USD",
        description="New Zealand Dollar vs US Dollar",
        decimal_factor=100000,
        minute_candles_start=date(2003, 5, 5),
        tick_start=date(2003, 5, 5),
    ),
}


def get_instrument(code: str) -> Instrument:
    """
    Look up an instrument by its Dukascopy symbol code (case-insensitive).

    Parameters
    ----------
    code:
        Symbol code, e.g. "XAUUSD" or "xauusd".

    Returns
    -------
    Instrument

    Raises
    ------
    ValueError
        If the instrument is not known to this project.
    """
    key = code.strip().upper()
    if key not in INSTRUMENTS:
        known = ", ".join(sorted(INSTRUMENTS))
        raise ValueError(
            f"Unknown instrument {code!r}. Known instruments: {known}. "
            "If you need another Dukascopy instrument, add it to "
            "INSTRUMENTS in instruments.py along with its correct "
            "decimal_factor -- an incorrect factor silently produces "
            "prices that are wrong by a factor of 100."
        )
    return INSTRUMENTS[key]
