"""GLD premium signal (FXI-50/66/67; forward tests F9 gold, F11 silver). One function for research and live (research-live parity).
z_d = (prem_d - mean of the prior 60 rows) / sd of the prior 60 rows (min 40); rows are SPDR archive days with a numeric premium
(US holidays dropped). Known from 09:30 New York on the next business day. Trade rule: |z| > 1.5 -> follow the sign for 5 trading days."""
from __future__ import annotations

import io

import pandas as pd

URL = "https://api.spdrgoldshares.com/api/v1/historical-archive?product=gld&exchange=NYSE&lang=en"


def premium_series(xlsx_bytes: bytes) -> pd.Series:
    d = pd.read_excel(io.BytesIO(xlsx_bytes), "US GLD Historical Archive")
    d["Date"] = pd.to_datetime(d.Date, format="%d-%b-%Y", errors="coerce")
    c = [k for k in d.columns if k.startswith("Premium")][0]
    s = pd.to_numeric(d.set_index("Date")[c].astype(str).str.replace("%", ""), errors="coerce")
    return s[s.index.notna()].dropna().sort_index()


def zscore(prem: pd.Series, win: int = 60) -> pd.Series:
    return (prem - prem.rolling(win, min_periods=40).mean().shift(1)) / prem.rolling(win, min_periods=40).std().shift(1)
