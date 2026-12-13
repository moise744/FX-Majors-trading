"""
dukascopy.py
=============
Everything that touches Dukascopy's public data feed format: URL
construction and `.bi5` binary decoding.

Feed overview
-------------
Dukascopy Bank publishes its historical market data for free over plain
HTTP -- no API key, no account. The data is served as many small
LZMA-compressed binary files (`.bi5`) at completely predictable URLs.

**One-minute candle URL** (what this project uses)::

    https://datafeed.dukascopy.com/datafeed/{SYMBOL}/{YYYY}/{MM}/{DD}/{BID|ASK}_candles_min_1.bi5

There is one such file per **calendar day**, containing every 1-minute
candle for that UTC day.

.. warning::
   **The month in the URL is 0-indexed.** January is ``00`` and December
   is ``11``, while the day and year are ordinary 1-indexed values. This
   off-by-one is the single most common reason a hand-rolled Dukascopy
   downloader silently fetches the wrong month's data. The
   :func:`build_candle_url` function below handles it for you.

Binary format
-------------
Despite the unusual extension, a `.bi5` file is simply an
LZMA-compressed stream (the "alone"/legacy LZMA container, not XZ). Once
decompressed, it is a flat array of fixed-size big-endian records.

**1-minute candle record** -- 24 bytes, struct format ``>5i1f``::

    Bytes   Type     Field
    0-3     int32    seconds offset from the start of the UTC day
    4-7     int32    open   (raw integer)
    8-11    int32    close  (raw integer)   <-- note the order!
    12-15   int32    low    (raw integer)
    16-19   int32    high   (raw integer)
    20-23   float32  volume

.. warning::
   **The on-disk field order is open, close, low, high** -- *not* the
   conventional open, high, low, close. Decoding these positionally as
   OHLC produces a dataset where every "high" is actually the close and
   every "low" is actually the high. :func:`decode_candles` reorders
   them correctly.

**Tick record** -- 20 bytes, struct format ``>3i2f`` (included for
completeness; this project downloads candles, not ticks)::

    Bytes   Type     Field
    0-3     int32    milliseconds offset from the start of the hour
    4-7     int32    ask (raw integer)
    8-11    int32    bid (raw integer)
    12-15   float32  ask volume
    16-19   float32  bid volume

Prices
------
Raw integer prices are divided by the instrument's **decimal factor** to
recover real prices (1000 for XAU/USD -- see instruments.py). Using the
wrong factor is silent and produces prices off by a factor of 100.

Empty days
----------
Weekends and market holidays return a **zero-byte body** (or, on some
days, HTTP 404). Both are normal and simply mean "no trading that day" --
they are not errors and are handled as such throughout this project.
"""

from __future__ import annotations

import lzma
import struct
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from typing import List, Literal

URL_ROOT = "https://datafeed.dukascopy.com/datafeed"

# struct formats, big-endian, as used by Dukascopy's feed.
CANDLE_STRUCT_FORMAT = ">5i1f"  # 24 bytes
TICK_STRUCT_FORMAT = ">3i2f"  # 20 bytes

CANDLE_RECORD_SIZE = struct.calcsize(CANDLE_STRUCT_FORMAT)  # 24
TICK_RECORD_SIZE = struct.calcsize(TICK_STRUCT_FORMAT)  # 20

PriceType = Literal["bid", "ask"]


@dataclass(frozen=True)
class Candle:
    """
    A single decoded, fully-scaled 1-minute OHLCV candle.

    Attributes
    ----------
    timestamp:
        The candle's **open** time, as a timezone-aware UTC datetime.
    open, high, low, close:
        Real prices (already divided by the instrument's decimal factor).
    volume:
        Dukascopy's reported volume for the bar. For spot metals and CFDs
        this is an indicative/tick-derived figure rather than true
        exchange volume -- see the README's data-quality notes.
    """

    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float


def build_candle_url(symbol: str, day: date, price_type: PriceType = "bid") -> str:
    """
    Build the Dukascopy URL for one day's 1-minute candle file.

    Handles the 0-indexed month described in the module docstring.

    Parameters
    ----------
    symbol:
        Dukascopy symbol code, e.g. "XAUUSD".
    day:
        The UTC calendar day to fetch.
    price_type:
        "bid" or "ask". Dukascopy publishes separate files for each side;
        downloading both lets you compute the spread per bar.

    Returns
    -------
    str
        The fully-qualified URL.

    Examples
    --------
    >>> build_candle_url("XAUUSD", date(2020, 1, 15))
    'https://datafeed.dukascopy.com/datafeed/XAUUSD/2020/00/15/BID_candles_min_1.bi5'
    """
    if price_type not in ("bid", "ask"):
        raise ValueError(f"price_type must be 'bid' or 'ask', got {price_type!r}")
    # Dukascopy months are 0-indexed: January == 00.
    zero_indexed_month = day.month - 1
    return (
        f"{URL_ROOT}/{symbol.upper()}/{day.year:04d}/{zero_indexed_month:02d}/"
        f"{day.day:02d}/{price_type.upper()}_candles_min_1.bi5"
    )


def build_tick_url(symbol: str, day: date, hour: int) -> str:
    """
    Build the Dukascopy URL for one hour's tick file.

    Provided for completeness / future use; this project downloads
    1-minute candles rather than ticks.
    """
    if not 0 <= hour <= 23:
        raise ValueError(f"hour must be 0-23, got {hour}")
    zero_indexed_month = day.month - 1
    return (
        f"{URL_ROOT}/{symbol.upper()}/{day.year:04d}/{zero_indexed_month:02d}/"
        f"{day.day:02d}/{hour:02d}h_ticks.bi5"
    )


def decompress_bi5(payload: bytes) -> bytes:
    """
    Decompress a raw `.bi5` payload.

    Dukascopy uses the legacy "LZMA alone" container rather than XZ, and
    some files declare an unknown uncompressed size. This function tries
    the permissive auto-detecting decoder first and falls back to
    explicitly requesting the alone-format decoder, so both variants
    decode correctly.

    A zero-length input yields a zero-length output (an empty/holiday
    day), which callers treat as "no data", not an error.

    Parameters
    ----------
    payload:
        The raw bytes as downloaded.

    Returns
    -------
    bytes
        The decompressed record stream.

    Raises
    ------
    lzma.LZMAError
        If the payload is non-empty but cannot be decoded by either
        strategy -- i.e. it is genuinely corrupt or truncated.
    """
    if not payload:
        return b""

    for fmt in (lzma.FORMAT_AUTO, lzma.FORMAT_ALONE):
        chunks: List[bytes] = []
        data = payload
        try:
            while True:
                decompressor = lzma.LZMADecompressor(fmt, None, None)
                chunks.append(decompressor.decompress(data))
                data = decompressor.unused_data
                if not data:
                    break
                if not decompressor.eof:
                    raise lzma.LZMAError(
                        "Compressed data ended before the end-of-stream marker"
                    )
            return b"".join(chunks)
        except lzma.LZMAError:
            if chunks:
                # We decoded at least one complete stream; trailing bytes
                # that don't parse are padding and can be ignored.
                return b"".join(chunks)
            continue  # Try the next format.

    raise lzma.LZMAError(
        "Could not decompress .bi5 payload with either FORMAT_AUTO or "
        "FORMAT_ALONE; the file is likely corrupt or truncated."
    )


def decode_candles(
    decompressed: bytes, day: date, decimal_factor: int
) -> List[Candle]:
    """
    Decode a decompressed 1-minute candle stream into `Candle` objects.

    This is where the two format traps described in the module docstring
    are handled:

      1. On-disk field order is **open, close, low, high** -- reordered
         here into conventional OHLC.
      2. Raw integer prices are divided by `decimal_factor`.

    The record's leading int32 is the number of **seconds** since the
    start of the UTC day, which is added to midnight of `day` to produce
    the candle's open timestamp.

    Parameters
    ----------
    decompressed:
        The output of :func:`decompress_bi5`.
    day:
        The UTC calendar day this file covers (used as the time base).
    decimal_factor:
        The instrument's price divisor, e.g. 1000 for XAU/USD.

    Returns
    -------
    list[Candle]
        Decoded candles in file order (chronological).

    Raises
    ------
    ValueError
        If the stream length is not a whole number of records, which
        indicates truncation or a decode error.
    """
    if not decompressed:
        return []

    remainder = len(decompressed) % CANDLE_RECORD_SIZE
    if remainder != 0:
        raise ValueError(
            f"Decompressed candle stream is {len(decompressed)} bytes, which is "
            f"not a whole number of {CANDLE_RECORD_SIZE}-byte records "
            f"({remainder} bytes left over). The file is likely truncated."
        )

    day_start = datetime(day.year, day.month, day.day, tzinfo=timezone.utc)
    candles: List[Candle] = []

    for (
        seconds_offset,
        raw_open,
        raw_close,
        raw_low,
        raw_high,
        volume,
    ) in struct.iter_unpack(CANDLE_STRUCT_FORMAT, decompressed):
        candles.append(
            Candle(
                timestamp=day_start + timedelta(seconds=seconds_offset),
                open=raw_open / decimal_factor,
                high=raw_high / decimal_factor,
                low=raw_low / decimal_factor,
                close=raw_close / decimal_factor,
                volume=float(volume),
            )
        )

    return candles


def decode_candle_file(
    payload: bytes, day: date, decimal_factor: int
) -> List[Candle]:
    """
    Convenience wrapper: decompress a raw `.bi5` payload and decode it
    into candles in one call.
    """
    return decode_candles(decompress_bi5(payload), day, decimal_factor)


def encode_candles_for_test(
    records: List[tuple], compress: bool = True
) -> bytes:
    """
    Build a synthetic `.bi5` payload from raw record tuples.

    This exists so the project's own test suite can exercise the decoder
    against known inputs without needing network access. Each tuple must
    be ``(seconds_offset, raw_open, raw_close, raw_low, raw_high, volume)``
    -- i.e. **Dukascopy's on-disk order**, so that a round-trip through
    :func:`decode_candles` proves the reordering logic is correct.

    Parameters
    ----------
    records:
        Raw record tuples in on-disk field order.
    compress:
        Whether to LZMA-compress the result (as the real feed does).

    Returns
    -------
    bytes
    """
    raw = b"".join(struct.pack(CANDLE_STRUCT_FORMAT, *r) for r in records)
    if not compress:
        return raw
    return lzma.compress(raw, format=lzma.FORMAT_ALONE)
