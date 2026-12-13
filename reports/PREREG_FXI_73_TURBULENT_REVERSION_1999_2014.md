# PRE-REGISTRATION FXI-73: independent-era check of mean reversion in turbulent regimes (the F6 family) on 1999-2014 (2026-11-22)

**Record:**
- FXI-30 (2015-2020): reversion paid more after turbulent periods (about +1.1%/yr vs +0.35% calm);
- forward F6 locked.

1999-2014 has never been used for this family. Fixed before any 1999-2014 value is computed. F6 unchanged.

## Rules (frozen; the FXI-30 construction on FRED H.10 noon rates)

- For each of the 7 USD pairs, daily log rate x, return r.
- **Turbulent day:** the 60-day sd of r ≥ the median of that sd over the prior 252 days.
- **Signal:** z = the 120-day z of x. Position = −sign(z) when \|z\| ≥ 1, held for the next day, on turbulent days only (otherwise 0).
- **Costs:**
  - per unit of position change: EURUSD 0.7, USDJPY/GBPUSD 1.0, USDCHF/USDCAD/AUDUSD 1.2, NZDUSD 1.5 bp (as FXI-30);
  - plus financing 1%/yr on \|position\|.
- Portfolio = the equal-weight average over the 7 pairs.

## Test

- **Primary:** the mean daily net > 0, one-sided HAC (20 lags), p < .05.
- **Also required:** positive in at least 10 of 16 years.

**Reported:**
- the calm-regime book (control);
- %/yr;
- Sharpe;
- max DD;
- per year.

## Interpretation

- **Pass:** turbulent reversion is supported in a second era → F6's prior is raised.
- **Fail:** a range-era effect.

## No rescue

Frozen.
