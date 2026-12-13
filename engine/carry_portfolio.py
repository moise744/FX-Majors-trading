"""G10 carry-premium decision engine (Stage 2 engineering for the only positive structure found by the FX macro program).

NOT an edge claim: an interest-income premium (post-2010 G10-only +0.05..+0.12%/m at any tested swap markup, SR 0.18-0.39; negative skew).
Rule (frozen from MACRO-27/30): monthly, rank the G10 currencies by the PRIOR month-end policy rate; long the top tercile (3), short the bottom
tercile (3), equal weight, dollar-neutral, gross exposure 1. Optional volatility scaling to a 5% annual target using the trailing-12-month
volatility of the portfolio's own monthly net returns (cap 3x) -- research variant MACRO-19/22 ('vol-scaled 5%').
The function is pure: it takes rates and returns weights; no I/O, so the live and research paths are identical (Part II Sec. II.10)."""
from __future__ import annotations

import numpy as np
import pandas as pd

G10 = ["USD", "EUR", "GBP", "JPY", "CHF", "CAD", "AUD", "NZD", "NOK", "SEK"]
BASE = "EUR"


def target_weights(rates: dict[str, float], members: list[str] = G10, k: int | None = None) -> dict[str, float]:
    """Weights per currency (vs the EUR base): +0.5/k for the k highest policy rates, -0.5/k for the k lowest.
    Uses rank(method='first') tie-breaking exactly as the research code; k defaults to round(n/3) with a minimum of 2."""
    s = pd.Series({c: rates[c] for c in members if c in rates and pd.notna(rates[c])}, dtype=float)
    if len(s) < 6:
        raise ValueError("need at least 6 currencies with a policy rate")
    kk = k if k is not None else max(2, int(round(len(s) / 3)))
    rk = s.rank(method="first")
    w = {c: 0.0 for c in members}
    for c in rk.nlargest(kk).index:
        w[c] = 0.5 / kk
    for c in rk.nsmallest(kk).index:
        w[c] = -0.5 / kk
    return w


def vol_scale(monthly_net_returns: pd.Series, target: float = 0.05, cap: float = 3.0, window: int = 12) -> float:
    """Scale factor for next month: target / trailing annualised vol (cap). Returns 1.0 until `window` months exist."""
    r = monthly_net_returns.dropna()
    if len(r) < window:
        return 1.0
    v = float(r.iloc[-window:].std() * np.sqrt(12))
    return float(min(cap, target / v)) if v > 0 else 1.0


def expected_monthly_income(weights: dict[str, float], rates: dict[str, float], base: str = BASE) -> float:
    """Interest income of the position for one month, in fraction of gross-1 notional: sum(w_i * (rate_i - rate_base)) / 100 / 12."""
    return sum(w * (rates[c] - rates[base]) for c, w in weights.items() if c in rates and base in rates) / 100.0 / 12.0
