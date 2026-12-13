# PRE-REGISTRATION FXI-36: does a country's news mood today predict its currency tomorrow? (GDELT, 2015-2020 discovery) (2026-11-21)

Written before any next-day tone-return statistic has been computed. The GDELT backfill (2015-02-18 → 2020-12-31) was validated in 6.7x. Earlier GDELT uses were contemporaneous around big moves (FXI-3: direction NULL) and volume → range (FXI-6: NULL); a next-day direction lead has not been tested. New family. V1/V2 untouched (GDELT is owned only to 2020; forward collection continues). The decay gate applies.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Economic | News mood (economic and political tone) shifts expectations; slower investors (real money, macro funds re-weighting over days) act after the news flow, so prices adjust over days, not minutes |
| Counterparty | Traders reacting only to scheduled data, who ignore the broad news flow |
| What makes them wrong | Under-weighting diffuse information (the limited-attention literature) |
| Prediction a noise pattern would not make | A positive **lead** (tone known at the decision close predicts the next day), stable across years, with the long-short portfolio net positive |

## Data and definitions (frozen)

**GDELT regions mapped to currencies:** US→USD, EA→EUR, UK→GBP, JP→JPY, CH→CHF, CA→CAD, AU→AUD, NZ→NZD.

**Daily tone:**
- the event-weighted mean of `tone_mean` (weights `n_events`) over GDELT files with first_known in FX day d (17:00 NY to 17:00 NY);
- a day with fewer than 20 events for a region is missing for that region.

**Signal:**
- z_c,d = (tone_c,d − mean of the prior 20 days) / sd of the prior 60 days;
- relative signal S_c,d = z_c,d − the mean of z over the currencies available that day (at least 6).

**Outcome:** the currency-index return (`engine.movements.ccy_index`, daily 17:00 NY mids, Dukascopy, `detector.prepare` validity) from close d to close d+1. Only 2015-2020 prices are loaded, asserted.

## Tests

- **T1:** the daily cross-sectional Spearman IC between S_c,d and the next-day index return. Mean IC > 0, one-sided Newey-West (5 lags) t-test on the daily IC series.
- **T2:** the long-short portfolio, long the 2 highest-S currencies and short the 2 lowest, equal weights, each held one day:
  - mean daily net return > 0, one-sided Newey-West;
  - **cost:** 1.5 bp per unit of turnover per currency (spread plus $7 commission, approximate, disclosed).
- **Holm across T1-T2.**

**Pass:**
- both Holm p < .05;
- the IC positive in at least 4 of 6 years;
- the decay gate (2019 + 2020 IC sum > 0).

**Reported:**
- per currency;
- the Goldstein-score version (descriptive);
- the contemporaneous IC (same-day tone vs same-day return) as a positive control: we expect a positive one if tone tracks news that moves currencies.

**Power:** about 1,450 days. The daily IC sd is about 0.35, so the se is about 0.009; an IC of 0.03 gives t ≈ 3.3.

## If it passes

A forward test on the live GDELT collection (F7), because no 2021+ GDELT is owned (V1 requires a new backfill, which is an owner decision on disk and time).

## No rescue

The windows (20, 60), the 20-event minimum, the 2 × 2 portfolio and the cost are frozen.
