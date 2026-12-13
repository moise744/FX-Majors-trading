"""Shared helper: point lookups of 1-minute mids for the 7 USD majors and a signed USD index return (USD strength, bp).
USD-base pairs (USDJPY, USDCHF, USDCAD) count +return; USD-quote pairs (EURUSD, GBPUSD, AUDUSD, NZDUSD) count -return."""
from __future__ import annotations
import numpy as np, pandas as pd
from engine.corpus import load_range

USD_BASE = ['USDJPY', 'USDCHF', 'USDCAD']
USD_QUOTE = ['EURUSD', 'GBPUSD', 'AUDUSD', 'NZDUSD']


class Mids:
    def __init__(self, start: str, end: str, pairs=None):
        self.p = {}
        for s in (pairs or USD_BASE + USD_QUOTE):
            P = load_range(s, start, end)
            sp = P.spread.fillna(P.spread.median())                      # missing-ask days: median-spread fill (DQ report)
            self.p[s] = pd.DataFrame({'bid': P.close.values, 'sp': sp.values, 'mid': (P.close + sp / 2).values}, index=P.index)

    def at(self, sym: str, ts, col: str = 'mid', tol_min: int = 10):
        d = self.p[sym]; i = d.index.searchsorted(ts, side='right') - 1
        if i < 0 or (ts - d.index[i]) > pd.Timedelta(minutes=tol_min): return np.nan
        return d[col].iloc[i]

    def usd_ret(self, t0, t1) -> float:
        """Mean signed USD-strength return across the 7 pairs between t0 and t1 (bp); NaN if any pair is missing."""
        out = []
        for s in self.p:
            a, b = self.at(s, t0), self.at(s, t1)
            if np.isnan(a) or np.isnan(b): return np.nan
            r = (b / a - 1) * 1e4
            out.append(r if s in USD_BASE else -r)
        return float(np.mean(out))
