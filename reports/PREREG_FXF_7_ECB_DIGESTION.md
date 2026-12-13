# PRE-REGISTRATION FXF-7: ECB decision days -> does EURUSD keep digesting the decision? (two-era discovery)

Written 2026-10-07 BEFORE computing. Same design as FXF-6, applied to the euro's own central bank and the most liquid pair.

## Data and PIT
- **Dates:** 8 scheduled monetary-policy decisions per year, from the ECB's own archive (`data/events/ecb_monetary_policy_decisions.csv`). Meeting accounts and the unscheduled 2020-03-18 evening announcement are excluded.
- **Timing:** the decision was published at 13:45 Frankfurt until mid-2022 and 14:15 after. To be safe under both schedules, the decision-and-press-conference window is **13:44 -> 16:30 Frankfurt** (Europe/Berlin clock, DST-aware).
- **Price:** EURUSD 1-minute mid (Dukascopy, median-spread fill).

## Tests (family of 3; pooled Holm)
- D = EURUSD 13:44 -> 16:30 Frankfurt; zD = D / sd(D over the prior 16 meetings).
- **E1:** rho(zD, EURUSD 16:31 Frankfurt -> next business day 16:30) > 0 (continuation).
- **E2:** rho(zD, 16:31 -> +3 business days 16:30) > 0.
- **E3 trade:**
  - if |zD| > 1, follow D's direction in EURUSD;
  - enter 16:35 Frankfurt at bid/ask, exit the next business day 16:30;
  - cost: measured spread with a 1.0-pip floor;
  - swap: 1 night (EUR-USD policy differential minus a 1%/yr markup).

## Two-era bar
- E1 or E2 has the positive sign in all four sub-periods (2015-17, 2018-19, 2020-21, 2022-23), with pooled Holm p < .05.
- E3 net > 0 in all four.
- 2024-25 is untouched.
