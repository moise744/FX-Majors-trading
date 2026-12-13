# PRE-REGISTRATION FXI-16: the policy cycle as a fundamental state, alone and as a filter for a technical trend rule (swing horizon, 2015-2020 discovery) (2026-11-21)

Written before any return has been computed with this signal. Counts only: the relative policy-cycle signal is non-zero in 79% of the 462 pair-months of 2015-07 to 2020-12 (2015 50%, 2017 98%). This is the owner's "fundamentals first, then technicals inside the right conditions" idea (2026-11-21), and Review 3 step 5. New family. V1/V2 untouched. **First study under the §18.2 decay gate.**

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Statistical | Q1: does a currency whose central bank is tightening relative to the Fed gain on the dollar over the next month? Q2: does a 3-month trend rule work better when the trend agrees with the policy cycle? |
| Economic | A tightening cycle raises expected returns on the currency over months (rate-path repricing is gradual: the market under-reacts to cycles); trends that are backed by fundamentals should persist more |
| Counterparty | Holders of the currency of the easing bank; trend-followers on trends without fundamental backing (which reverse) |
| What makes them wrong | Slow recognition of a cycle turn |
| Execution | Monthly rebalancing at the month-end close; real spreads; swap markup 1%/yr on gross notional |
| Prediction a noise pattern would not make | Q2: filtered trends beat unfiltered trends, and trends *against* the cycle do worse than average |

## Data (validated)

- **Rates:** `policy_rates_v6.csv` (6.61 validation).
- **Spot:** Dukascopy month-end mids of the 7 USD majors (the FXENG-2 construction).
- **Second source:** ECB reference rates.

## Definitions (frozen)

- **Policy signal per currency i vs USD:** P_i = sign((r_i(m) − r_i(m − 6)) − (r_USD(m) − r_USD(m − 6))), with rates at the month-end known at decision time (rounded to 0.0001; 0 = no relative change).
- **Trend signal:** T_i = sign(log spot change of i vs USD over the last 3 months).
- **Monthly total return of currency i vs USD:** spot change + (r_i − r_USD) / 12 / 100.
  - Costs: the real half-spread × 2 on any position change, plus a 1%/yr markup on the gross notional.
- **Q1 (fundamental alone):** hold P_i (long, short or flat) in each of the 7 currencies with weight 1/7. The monthly portfolio net return is the mean over i of P_i × return_i − costs.
- **Q2 (technical inside the fundamental condition):**
  - **Filtered:** hold T_i only where T_i = P_i ≠ 0, else flat.
  - **Unfiltered:** hold T_i in every currency.
  - **Against:** hold T_i only where T_i = −P_i.
  - All with weight 1/7.

## Tests (one-sided; Holm across T1-T2)

- **T1 (Q1):** the mean monthly net return of the policy portfolio > 0 (HAC t, 3 lags).
- **T2 (Q2):** the mean monthly net of filtered minus unfiltered > 0 (HAC t), and filtered > 0.

**Pass:**
- Holm p < .05;
- the same sign in at least 4 of 6 years;
- **decay gate:** the sum of 2019 + 2020 ≥ 0.

**Reported:**
- the "against" portfolio;
- Sharpe, worst month and drawdown;
- by year;
- the ECB-reference reproduction;
- the share of months active;
- a $500 path at 1:1.

**Power (stated now):** about 66 months. A monthly Sharpe of 0.25 (about 0.87 a year) gives power about 0.7. Smaller premia (annual Sharpe 0.3-0.5) are not detectable (about 0.2-0.3). A fail is "not shown at this n".

## Interpretation (stated now)

- **T1 passes:** central-bank cycles drive swing-horizon currency trends (a fundamental state with direction). Next: V1, then an engineering study.
- **T2 passes:** the owner's idea is confirmed in one form: trends backed by the policy cycle are better than blind trends. This opens a programme of **state-conditioned technical rules**.
- **Both fail:** the policy cycle is priced (the market anticipates it); technicals gain nothing from this filter.

## No rescue

The signal windows (6 months for rates, 3 months for the trend), weights, costs and tests are frozen. Other windows are new IDs.
