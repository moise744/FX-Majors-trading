# PRE-REGISTRATION FXI-58: does oil lead the Canadian dollar by a day or a week? (discovery 1999-2014; one-shot held-out 2015-2025) (2026-11-21)

Written before any oil × CAD lead statistic has been computed. Not tested before in this repository (no oil series was owned). Literature: Ferraro, Rogoff and Rossi (2015) find a strong **contemporaneous** daily oil-CAD link but weak lagged predictability; this tests the lag honestly. Fresh family: 1999-2014 for discovery (never used for oil/CAD), 2015-2025 one-shot held-out.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Economic | Oil revenue drives Canadian export receipts and investment flows; exporters and real-money accounts convert and re-hedge over days and weeks, so CAD could adjust with a lag |
| Counterparty | Slow commercial hedgers |
| Prediction a noise pattern would not make | A **lagged** positive link (oil today → CAD later), stable across years |

## Data (frozen)

- **Oil:** FRED DCOILWTICO (WTI spot, the daily close about 14:30 ET), SRC-74.
- **CAD:** FRED DEXCAUS noon New York rate; CAD value = 1/rate.
- Holiday NaNs dropped. **Any day or week with a WTI price ≤ 0 is dropped** (April 2020, disclosed).

## Tests (one-sided, slope > 0; Holm across 2; Newey-West)

- **T1 daily:** the oil log return close d−1 → close d vs the CAD return noon d+1 → noon d+2. The gap skips the immediate reaction.
- **T2 weekly:** the oil return over the week to Friday's close vs the CAD return from the next Monday noon to the following Monday noon.

**Pass (discovery 1999-2014):**
- Holm p < .05;
- the slope positive in at least 10 of 16 years.

**Reported:**
- the contemporaneous positive control (the oil daily return vs the CAD noon d−1 → noon d+1 return, which spans the oil close);
- the trade: follow the oil sign (weekly: long CAD after an oil-up week), cost 1.5 bp per round trip;
- per year.

**Held-out:** if a test passes, 2015-2025 one-shot: slope > 0, one-sided p < .05, positive in at least 6 of 11 years.

## No rescue

The lags, windows and the ≤ 0 rule are frozen.
