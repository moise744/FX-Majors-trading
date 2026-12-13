"""Dukascopy raw tick files (.bi5): LZMA 'alone' container; records are 20 bytes big-endian:
uint32 ms-offset-from-hour, uint32 ask, uint32 bid, float32 ask volume, float32 bid volume. Prices are integer points
(divide by 1e5 for 5-digit pairs, 1e3 for JPY pairs)."""
from __future__ import annotations
import lzma, struct
import numpy as np, pandas as pd

def decode_ticks(raw: bytes, hour_start_utc: pd.Timestamp, point: float) -> pd.DataFrame:
    if not raw: return pd.DataFrame(columns=['ask', 'bid'])
    data = lzma.decompress(raw, format=lzma.FORMAT_ALONE)
    n = len(data) // 20
    arr = np.frombuffer(data[:n * 20], dtype='>u4,>u4,>u4,>f4,>f4')
    ms, ask, bid = arr['f0'].astype('int64'), arr['f1'] * point, arr['f2'] * point
    idx = hour_start_utc + pd.to_timedelta(ms, unit='ms')
    return pd.DataFrame({'ask': ask, 'bid': bid}, index=idx)

def encode_ticks_for_test(rows, ) -> bytes:
    """Build a synthetic .bi5 payload (for boundary tests): rows = [(ms, ask_int, bid_int)]."""
    body = b''.join(struct.pack('>IIIff', ms, a, b, 1.0, 1.0) for ms, a, b in rows)
    return lzma.compress(body, format=lzma.FORMAT_ALONE)
