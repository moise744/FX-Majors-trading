"""Owner risk rule (RESEARCH_RULES.md §15): fixed $ risk per trade -> lot size from stop distance. Majors only (USD on one side)."""
from __future__ import annotations
import math

PIP = {'USDJPY': 0.01}
LOT_UNITS = 100_000

def pip_size(pair: str) -> float:
    return PIP.get(pair.upper(), 0.0001)

def pip_value_per_lot(pair: str, price: float) -> float:
    """USD value of 1 pip for 1.0 standard lot. USD-quote pairs (EURUSD...): $10. USD-base pairs (USDJPY, USDCHF, USDCAD):
    units x pip / price."""
    p = pair.upper()
    if p.endswith('USD'): return LOT_UNITS * pip_size(p)
    if p.startswith('USD'): return LOT_UNITS * pip_size(p) / price
    raise ValueError('only USD majors supported; crosses need a conversion rate')

def lot_size(pair: str, price: float, stop_pips: float, risk_usd: float = 4.0, step: float = 0.01) -> float:
    """Largest lot (rounded DOWN to the broker step) whose stop loss does not exceed risk_usd; 0.0 = skip the trade."""
    raw = risk_usd / (stop_pips * pip_value_per_lot(pair, price))
    lots = math.floor(raw / step + 1e-9) * step
    return round(lots, 6)
