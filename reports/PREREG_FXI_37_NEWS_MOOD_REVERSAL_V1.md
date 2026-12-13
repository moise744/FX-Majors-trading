# PRE-REGISTRATION FXI-37: does a currency fall the day after its news mood improves? One-shot V1 test, 2021-2023 (2026-11-21)

**Origin (post hoc, disclosed):** FXI-36 (RESEARCH_RULES.md 6.90) pre-registered a *positive* lead and FAILED. The opposite sign appeared instead: daily IC −0.025 (t −2.55), negative in **6/6 years** 2015-2020. CHF, GBP, JPY and CAD were the most negative.

Written before any 2021+ GDELT file is downloaded. The GDELT 2021-2023 backfill is started only after this file is saved.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Economic | A mood-driven over-reaction: good-news days attract flow that reverses; or a risk channel, where bad news in one economy coincides with global stress that lifts safe havens later |
| Counterparty | Headline-driven traders who buy on good news |
| Prediction a noise pattern would not make | The negative sign persists on untouched years |
| Mechanism | **UNRESOLVED**, so the anomaly rules apply: a confirmation needs α ≤ .01 or two held-out passes |

## Rules (frozen; FXI-36 construction, sign reversed)

- Signal S_c,d exactly as in FXI-36:
  - 20-event minimum;
  - z against the prior 20-day mean and the prior 60-day sd;
  - minus the cross-sectional mean;
  - at least 6 currencies.
- The z windows warm up on late-2020 GDELT (as a baseline only).
- Outcome: the next-day currency-index return, close d → d+1, Dukascopy 2021-2023 (warm-up prices from 2020).

## Tests

- **T1:** mean daily IC < 0, one-sided Newey-West (5 lags).
- **T2:** a 5-day reversed long-short. Each day, form W = long the 2 lowest-S and short the 2 highest-S currencies (equal weights); hold the average of the last 5 days' W (5 overlapping sleeves). Turnover cost 1.5 bp per unit. Mean daily net > 0, one-sided Newey-West (10 lags).
- **Holm across T1-T2.**

**Pass (anomaly bar):**
- T1 Holm p ≤ .01 and T2 Holm p < .05;
- IC negative in at least 2 of 3 years.

**Reported:**
- the daily reversed long-short (turnover about 2.2/day);
- per currency;
- per year;
- the same-day IC.

## Discovery reference for T2

The discovery value of the 5-day reversed portfolio was computed after this file was written and saved. It is reported in RESEARCH_RULES.md 6.90 as information only; it does not change these rules.

## Interpretation (stated now)

- **Pass:** a news-mood reversal effect that survives untouched years. Next: V2 (2024-2025 GDELT, another backfill) and the forward record.
- **Fail:** REJECTED. The 2015-2020 sign was period-specific or chance.

## No rescue

V1 is spent for the mood family after this run.
