# MACRO-2: market-priced rate-expectation states (10y direction, curve slope) vs relative FX returns

**2026-09-26** · `scripts/macro_test_yield_state.py` · OECD MEI monthly 10y and 3m rates (DBnomics; EUR proxied by Germany; series end 2024-01), ECB fixings. Monthly sampling; horizons 1/3/6 months; 28 pairs; dev 2015-2020, val 2021-2023. No costs.

**Pre-registered:** Direction Dy = 3-month change in 10y yield, X minus Y, expected sign **positive**; Slope S = (10y - 3m) X minus Y, expected sign **positive**. Statistic = mean over pairs of sign(state) x forward relative return; block bootstrap.

| State | h (months) | Dev mean (p) | Val mean (p) | Dev hit | Val hit |
|---|---|---|---|---|---|
| Direction | 1 | -0.32% (0.001) | -0.03% (0.85) | .453 | .496 |
| Direction | 3 | -0.28% (0.11) | +0.15% (0.57) | .476 | .498 |
| Direction | 6 | +0.27% (0.59) | +0.26% (0.32) | .514 | .517 |
| Slope | 1 | -0.20% (0.09) | +0.17% (0.22) | .474 | .520 |
| Slope | 3 | -0.35% (0.21) | +0.42% (0.23) | .458 | .539 |
| Slope | 6 | -0.37% (0.20) | +0.72% (0.19) | .474 | .569 |

**Reading.** NULL for both pre-registered signs. Direction at 1 month is significant in development but with the OPPOSITE sign (a relative yield rise is followed by underperformance) and vanishes in validation; slope flips sign between blocks (negative in dev, positive in val, none significant). Together with MACRO-1 (all six policy-direction cells also negative), this is a recurring texture, not a finding: at 1-month horizon, relative-rate rises have been followed by weak reversal in 2015-2020 only. Caveats: monthly averages contemporaneously overlap the month's FX move (part of the 1-month effect may be a contemporaneous/lagged artifact); validation is only 36 months; 28 pairs contain only 7 independent currencies. Not adopted as a reversed hypothesis. A fresh, independently pre-registered test would need genuinely new data (rates beyond 2024-01) or expected-path data (OIS).

Classification: **NULL**. Not logged against any variant budget.
