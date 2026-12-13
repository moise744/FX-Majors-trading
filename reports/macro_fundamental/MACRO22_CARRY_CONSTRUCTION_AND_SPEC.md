# MACRO-22: carry-premium construction, and what a practical version would look like

**2026-09-26** · `scripts/macro_test_carry_variants.py`. Three ex-ante variants pre-registered (no tuning), all reported, net of 3bp/leg turnover and 0.5%/yr swap markup, income included:

| Variant | All-sample SR (t) | Post-2010 SR (t) | Max DD all / post-2010 |
|---|---|---|---|
| V0 top-2/bottom-2 by policy rate | 0.40 (2.1) | 0.34 (1.4) | -51.7% / -12.8% |
| V1 rank by carry / realised vol | 0.30 (1.6) | 0.33 (1.4) | -48.8% / -13.0% |
| V2 rank-weighted, all 8 currencies | 0.29 (1.5) | 0.21 (0.8) | -22.9% / -7.2% |
| V3 V2 vol-targeted 5% | 0.31 (1.6) | 0.17 (0.7) | -23.9% / -13.9% |
| **V0 vol-targeted 5% (cap 3x)** | **0.45 (2.3)** | **0.34 (1.4)** | **-19.8% / -9.1%** |

**Result: none of the three "better-conceived" constructions beats the simplest one; the simple top-2/bottom-2 rule with trailing-vol scaling is the best of everything tested** (V1 and V2 dilute the effect; the diversification and ex-ante Sharpe ideas did not help with only 8 currencies). NULL for the improvements (expectation not met); no candidate changes.

## Practical spec and honest expectations (engineering judgement, not evidence)
- Monthly rebalance; long the 2 highest and short the 2 lowest policy-rate currencies vs the rest of the 8 (0.5 each), scaled to a 5% annual-vol target using trailing 12-month portfolio vol (cap 3x); flat rule: none (the VIX filter was rejected).
- Expected: all-sample about +2.5%/yr at 5% vol (Sharpe 0.45); post-2010 about +1.8%/yr (Sharpe 0.34, t 1.4, i.e. not statistically distinguishable from zero); worst historical month -7% and max drawdown -20% at that scale (2008). Return is mostly interest income; spot contributes about zero. Negative skew (crash risk) remains.
- Unknowns that would change it: real broker swap rates and markups (assumed 0.5%/yr), margin/leverage costs, execution of 4 legs monthly, and the fact that the premium is concentrated pre-2008.
- Classification: **structural premium, MARGINAL; not a predictive edge; not recommended as an "edge" claim.** It is a decision for the owner whether a ~2%/yr, low-significance premium is worth operating.
