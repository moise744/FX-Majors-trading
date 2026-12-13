# PRE-REGISTRATION FXI-71: does gold move differently over the last 3 business days of the month? (discovery 2006-2014; held-out 2015-2025) (2026-11-22)

Written before any gold month-end statistic has been computed. Month-end FX fix flows were tested for currencies (FXI-18/19), not gold. The direction is **not** predicted (rebalancing could sell winners or buy losers), so the test is **two-sided**, with weak priors, stated now.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Mechanism | Month-end portfolio rebalancing and benchmark-tracking flows by multi-asset funds that hold gold (non-profit, calendar-driven) |
| Prediction a noise pattern would not make | The same-sign month-end gold move in most years of two eras |

## Rules (frozen)

- **Window:** the 17:00 NY close of business day N−4 → the close of the last business day N of the month (3 trading days; US business days).
- **Price:** gold mid, Dukascopy (validated).
- **Control:** all other 3-business-day windows of the month (non-overlapping blocks starting at business day 1).

## Test

- **Primary:** month-end mean ≠ control mean, two-sided Welch, p < .05.
- **Also required:** the same sign in at least 7 of 9 years.

**Held-out (only if a pass):** 2015-2025 one-shot, the same sign, two-sided p < .10, at least 7 of 11 years.

**Reported:**
- the month-end window conditional on the month's gold return so far (rebalancing reading: a negative relation if winners are sold);
- the trade (the sign from discovery) with costs + financing.

## No rescue

The window is frozen.
