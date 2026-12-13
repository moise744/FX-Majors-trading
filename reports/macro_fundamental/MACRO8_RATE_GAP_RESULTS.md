# MACRO-8: state-vs-price gap for the RATE dimension (independent replication of the MACRO-7 idea)

**2026-09-26** · `scripts/macro_test_gap_rates.py` · BIS policy rates (dated facts), ECB fixings, 7 currencies vs USD, same construction as MACRO-7 with NO new tuning: state = 63d change in (policy rate c - USD); gap = causal-beta x state - 63d currency change; gap>0 (currency 'behind') -> catch-up (+). h=20/60, weekly sampling, mean over currencies.

| h | dev 2015-20 | val 2021-25-06 | oos 2025-07+ | all |
|---|---|---|---|---|
| 20 | +0.16% (p .12, hit .58) | +0.15% (.37, .55) | -0.03% (.76, .45) | +0.14% (.13) |
| 60 | +0.45% (p .067, hit .56) | **+0.66% (p .031, hit .56)** | **-0.32% (.15, .40)** | +0.47% (p .013, hit .55) |

Per-currency mean at h=60: all seven positive (EUR +0.21%, GBP +0.22%, JPY +0.62%, CHF +0.43%, CAD +0.53%, AUD +0.50%, NZD +0.85%). Per-year (h=60): positive in 11 of 12 calendar years (2020 exactly 0, 2025/2026 ~0).

**Reading.** A second, mechanistically different state (relative policy tightening) shows the same catch-up sign as the commodity gap (MACRO-7): positive in dev and validation, in every currency, in almost every year. **But the fresh window 2025-07 to 2026-09 is negative for the rate gap** (h=60 -0.32%, hit 40%, p .15), and the AUD commodity gap has only 4 non-overlapping oos trades, also negative. The oos window is ~14 months (about 10 independent 60-day observations), so it can neither confirm nor kill the idea, but it means the family has NOT yet passed a true out-of-sample test. Overlapping observations inflate the p-values.
**Classification: MARGINAL.** The 'state-vs-price gap' family (MACRO-7 commodity + MACRO-8 rates) is the program's first coherent thread. Pre-committed next steps: (1) keep both constructions frozen and append oos data; (2) test whether the two gaps are the same information (correlation of the two signed series) and whether a *combined* frozen gap improves the fresh window - only after each is examined alone; (3) year-block and currency-leave-out robustness; (4) real spreads and swap. No tuning of n=63/beta=252 (the MACRO-7 grid already shows 126-day lookbacks fail).
