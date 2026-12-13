# MACRO-4: inflation, labour and valuation (PPP) states vs relative FX returns

**2026-09-26** · `scripts/macro_test_real_economy_states.py` · OECD MEI monthly (DBnomics), ECB fixings; all states lagged 2 months (publication lag; quarterly NZ/CH ffilled); dev 2015-20, val 2021-23. JPY CPI ends 2021-06 in the mirror (JPY pairs drop out of inflation/PPP states afterwards). Costs not applied.

**Pre-registered signs:** INF + ; UNE (lower unemployment vs peer) + ; UNEd (improving labour) + ; PPP (overvalued mean-reverts, 36m real appreciation) + at 6-12 months (weak expected).

| State | h (m) | Dev mean (p) hit | Val mean (p) hit |
|---|---|---|---|
| INF | 1/3/6 | ~0 (0.96/0.76/0.92) | ~0 to +0.2% (0.47/0.75/0.76) |
| UNE | 6 | +0.46% (0.12) .531 | **-1.84% (0.011) .342** |
| UNEd | 1 | +0.09% (0.41) | +0.27% (0.035) .542 |
| UNEd | 6 | +0.38% (0.44) | +0.53% (0.32) |
| **PPP** | 6 | **+0.92% (0.07) .562** | **+0.47% (0.023) .528** |
| **PPP** | 12 | **+1.72% (0.17) .581** | **+0.64% (<0.001) .538** |

**Reading.** INF null. UNE flips sign between blocks (unstable; 2021-23 hiring/inflation regime): NULL. UNEd same-signed in both blocks but weak. **PPP valuation is the first state in this program with the same pre-registered sign in both blocks at both horizons** (hit rates 53-58%), consistent with the literature (slow real-exchange-rate reversion; Rogoff 1996). Caveats: monthly observations at 6-12 month horizons overlap heavily (bootstrap p-values are optimistic), only 72+36 months, JPY drops out of val, CPI-yoy sums are an approximation of the real exchange rate, dev is not individually significant. **MARGINAL** (both blocks correctly signed, dev not significant). Priority next: replicate with the primary BIS real effective exchange rate (current through 2026) as a genuinely fresh window (MACRO-5).

Classification: INF NULL; UNE NULL (sign flip); UNEd NULL/weak; PPP MARGINAL. Not logged against any variant budget.
