# MACRO-6 / MACRO-7: commodity (terms-of-trade) state, and the state-vs-price GAP

**2026-09-26** · scripts `macro_test_commodity_states.py`, `macro_test_fundamental_price_gap.py`, `macro_test_gap_robustness.py`, `macro_test_gap_nonoverlap.py` · WTI, copper (owned, market-priced, never revised), ECB fixings vs USD · dev 2015-20 / val 2021-25-06 / oos 2025-07..2026-09 · no costs.

## MACRO-6 (state alone) - pre-registered: CAD~oil +, AUD~copper +, JPY~oil - (63d change, prior-day info)
Contemporaneous co-movement is strong (CAD/oil corr +0.63, AUD/copper +0.66 in dev) but the state has **no forward lead**: forward signed means are ~0 or NEGATIVE (CAD/oil 60d: dev -1.0% p=0.005, oos -1.3%, hit 18%); JPY/oil has no link. **NULL** - the commodity move is already in the currency price when it becomes visible (the "priced already" outcome the directive warns about).

## MACRO-7 (the gap) - pre-registered: gap = commodity move x rolling causal beta - currency move; gap>0 (currency 'behind') -> currency catches up (+), 20/60 days
Frozen main (63-day change, 252-day beta), h=60:

| Pair | dev mean (p, hit) | val | oos 2025-07+ |
|---|---|---|---|
| AUD~copper | +0.74% (0.09, .59) | +1.38% (0.007, .63) | +0.72% (0.36, .48) |
| CAD~oil | +0.28% (0.31, .49) | +0.28% (0.29, .56) | +0.73% (0.017, .72) |

**Robustness grid (all cells reported, h=60):** lookback 42 and 63 days x beta window 126/252/504: **all 36 block cells are positive** (12 configurations x dev/val/oos, both currencies). Lookback 126 days is unstable (AUD oos -1.1 to -1.4%, CAD dev/val ~0): the catch-up exists for 2-3 month gaps, not 6-month ones. **Non-overlapping 60-day sampling** (frozen definition, 12 phase offsets, 49 trades each): AUD mean +0.99% per trade, 10/12 offsets positive, median p=0.093, hit 60%; CAD +0.32%, 9/12 offsets positive, median p=0.28, hit 53%. Calendar years positive: AUD 8/12, CAD 8/12 (2015 and 2021 negative for both).

**Reading.** First state-vs-price relationship in the macro program with the pre-registered sign in every block and across a neighbourhood of definitions. Effect is small but large relative to FX cost: ~+1.0% per 60-day trade for AUD vs a round-trip spread of a few bp (spot only; carry/swap not yet charged). Weaknesses: dev is not individually significant (p 0.09), overlapping p-values are optimistic, one currency-commodity pair with a solid link (AUD/copper), CAD weaker; 49 non-overlapping trades; 2026 oos AUD only +0.7% with p=0.36.
**Classification: MARGINAL (promising lead), not SUPPORTED.** Pre-registered for the next steps: (1) real Dukascopy AUDUSD/USDCAD spreads and swap/carry cost, (2) frozen out-of-sample as data accumulate (ECB fixings, copper/oil stay current), (3) test the same 'gap' idea for other state-price pairs with a real mechanism (e.g. relative-rate-expectation gap vs currency) rather than tuning this one, (4) do NOT tune lookback/beta beyond the neighbourhood reported.

## Addendum: carry and cost (MACRO-7c, `macro_test_gap_carry_cost.py`)
Non-overlapping 60-day trades, frozen definition. Adding the policy-rate carry of the position (BIS rates x 84/365) and an assumed 3bp round-trip cost barely changes anything: AUD all-sample spot +0.73%, spot+carry +0.74%, net +0.71% per trade (hit 63%, n=49, p=0.17); CAD +0.61% / +0.60% / +0.57% (hit 59%, p=0.21). By block AUD: dev +0.57% net (n=26), val +1.32% net (n=19, hit 79%), **oos +2025-07 onward -1.35% (n=4)**. So **cost and carry are not the binding constraint; sample size is** (49 independent trades, single-offset p≈0.2, oos has only 4 trades and is negative for AUD). Classification stays MARGINAL. Real Dukascopy AUD/CAD spreads (not on disk; the background download was rate-limited at ~3.5 s/file) would only refine a 3bp assumption that is already ~0.4% of the average trade.
