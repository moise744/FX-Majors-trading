# MACRO-20 / MACRO-21: structural flow-calendar effects, and whether the Fed regime explains the era flips

**2026-09-26** · `macro_test_flow_calendar.py`, `macro_test_factor_fed_regime.py`.

## MACRO-20 (pre-registered): month-end hedge rebalancing and the London 4pm fix
- **A. Month-end rebalancing** (USD-strength return on the last trading day, and the last three days, signed by -sign(S&P MTD); expected positive): 132 months. Last 3 days: dev 2015-20 **+0.19% (p .02, hit .54)**, val 2021-25 **-0.03%** (last day: dev +0.09% p .06, val **-0.08%** p .10); corr(MTD, last-day USD) +0.08 (expected negative). Sign flips across 2020/21 -> **NULL** (S&P MTD alone is only a proxy for the relative-equity-performance channel).
- **B. 4pm London fix** (15:30-15:55 move vs the next 16:05-16:35): 2,837 days, no reversal (continuation +0.0007% p .64); fading costs about 0.4bp spread -> net -0.005% (p .00, wrong sign). Month-end days: dev +0.003% / val -0.018% (p .03), sign flip. **NULL** (consistent with the post-2015 fix reforms).

## MACRO-21: do carry, momentum and value change sign with the US policy regime?
Regime (exogenous, no fitting): TIGHTENING = US policy rate up >= 0.5pp over the prior 12 months (98 months) vs EASING/FLAT (235). 2000-2026 holds 4 tightening and 5 easing episodes, so replication is by episode. Pre-registered credibility rule: sign consistent in >= 3 episodes of the regime AND regime difference significant.
| Factor (monthly, 8 ccy) | Tightening | Easing/flat | Difference (t) |
|---|---|---|---|
| Carry, spot | +0.14%/m | +0.14%/m | -0.01% (0.0) |
| Carry + income, net | +0.39%/m (episodes +0.16, +0.98, +0.01, +0.18) | +0.34%/m (+0.59, +0.98, +0.12, +0.43, +0.11) | +0.05% (0.2) |
| Momentum 12-1 | +0.18%/m | -0.01%/m | +0.19% (0.7) |
| Value (REER 36m) | **-0.26%/m** (episodes -0.49, +0.16, -0.44) | **+0.17%/m** (+0.14, +0.23, +0.21, -0.11) | **-0.43% (-1.6)** |
**Reading.** The Fed cycle does not explain the era flips for carry or momentum (differences ~0). Value shows the neatest pattern (works in easing, fails in tightening; 5 of 7 episodes match), but the difference is not significant (t -1.6) and the tightening evidence is 2 of 3 episodes, so it fails the pre-registered rule: **NULL, a watch item only** (plausible mechanism: hiking cycles trend the dollar's real value upward). Net carry income is positive in every tightening and easing episode (all nine), reinforcing that the only steady return source is the income premium. Not logged against any variant budget.
