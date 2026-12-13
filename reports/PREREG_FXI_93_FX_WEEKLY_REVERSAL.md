# PRE-REGISTRATION FXI-93: short-term (weekly) cross-sectional currency reversal with stops (FRED H.10; discovery 1991-2005, one-shot check 2006-2025) (2026-11-29)

**Idea from the literature:** short-horizon return reversal from liquidity provision. Price pressure from large one-week flows partly reverts (Lehmann 1990 for stocks; currency versions in Menkhoff et al. 2012's short-horizon sorts).

**Earlier, related:**
- FXI-91 monthly momentum was negative in 1991-2005, which is consistent with reversal;
- FXI-27/72: neighbour-cross mean reversion, a different (relative-value) construction.

Written before any result.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Economic | Large one-week flows (hedging, repatriation, rebalancing) push currencies past fair value; liquidity providers who absorb them are paid by the later reversal |
| Counterparty | The forced, non-price-sensitive flow of the prior week |
| Prediction a noise pattern would not make | Buying last week's losers / selling winners beats random assignments of the same size, in both periods |

## Rules (frozen; FXI-91 data, legs, stops and costs, but weekly)

**Rebalance:** at the last FRED close of each Friday week (W-FRI); hold for the next week.

**Legs:** long the 2 currencies with the lowest prior-week return, short the 2 highest (vs USD).

**Stops:** per leg, k × N20 on daily closes, **k = 3 primary** (2 and 4 reported for robustness).

**Returns per leg:**
- carry accrual from the OECD 3-month rates, lagged one month;
- costs 3 bp per leg per rebalance + 1%/yr financing.

## Test (discovery 1991-2005)

**Pass if all hold:**
- mean weekly net > 0, Newey-West (4 lags) one-sided p < .05;
- positive in at least 9 of 15 years;
- k 2 / 4 the same sign;
- above the 95th percentile of 500 random 2-long / 2-short assignments.

**Check 2006-2025 (only if passed):** mean > 0, p < .10.

## No rescue

Frozen.
