# PRE-REGISTRATION FXI-67: does the GLD premium also predict silver over the next 5 days? (discovery 2006-2014) (2026-11-21)

Written before any GLD-premium × silver statistic has been computed.

**Silver data validated** (6.125): `scripts/validate_silver_data_2003_2025.py`. World Bank monthly median \|dev\|: 2003 12% (max 92%, **unusable**); 2004-2005 0.4% but hundreds of > 3% minute jumps; **2006-2025 0.1-0.4%** (2025 max 4.9% = the October 2025 London squeeze). → The discovery period is 2006-2014 (clean, never used for silver). 2015-2025 is held out.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Economic | A GLD premium marks investment demand for precious metals running ahead of the metal; that demand spills into silver (correlated retail/ETF buying), and silver lags |
| Counterparty | Authorized participants and dealers sourcing metal after the demand |
| Prediction a noise pattern would not make | Premium z → a positive silver return over the next 5 days beyond silver's own prior-day move |

## Rules (frozen; the FXI-50/66 construction, outcome = silver)

- **Signal:** z of the GLD 4:15 pm premium vs the prior 60 rows, known from 09:30 NY on d+1.
- **Outcome:** the silver mid (Dukascopy) 09:30 NY d+1 → 09:30 NY d+6.
- **Control:** silver 09:30 d → 09:30 d+1.

## Test

- **Primary:** the z coefficient > 0, HAC (10 lags), one-sided p < .05.
- **Also required:** positive in at least 6 of 9 years.

**Reported:**
- the same regression with gold as the outcome on the same days (reference);
- the trade at \|z\| > 1.5, non-overlapping, with costs = the silver spread + $0.035/oz + financing (long: Fed funds + 2.5%; short: 2.5%).

**Held-out (only if a pass):** 2015-2025 one-shot, p < .10, positive in at least 6 of 11 years.

## No rescue

The construction is frozen.
