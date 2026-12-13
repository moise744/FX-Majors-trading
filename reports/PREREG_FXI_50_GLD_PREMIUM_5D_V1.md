# PRE-REGISTRATION FXI-50: the GLD premium → gold over the next 5 days, one-shot V1 test 2021-2023 (2026-11-21)

**Origin (post hoc, disclosed):** FXI-49 pre-registered only the next-24 h test, which FAILED (+3.3 bp/z, p .14). The script, copied from FXI-48, also printed a 5-day regression that was **not in the FXI-49 pre-registration**: +11.5 bp per z (t 2.13, one-sided p .017), positive 4/6 years (2015 and 2018 about 0). It is treated as a post-hoc lead and tested once here. Written before any 2021+ GLD premium value is loaded. V1 is spent for the GLD-premium family after this run.

## Rules (frozen; the FXI-49 construction)

- **Signal:** z = (premium − the mean of the prior 60 rows) / the sd of the prior 60 rows (warm-up rows from late 2020 as a baseline only); known from 09:30 NY on d+1.
- **Outcome:** R5 = the gold log return from 09:30 NY on d+1 to 09:30 NY on d+6.
- **Control:** the return from 09:30 d to 09:30 d+1.
- Dukascopy gold, 2021-2023.

## Test

- **Primary:** the z coefficient > 0, HAC (10 lags), one-sided p < .05.
- **Also required:** positive in at least 2 of 3 years.

**Reported:**
- a 5-day trade, entered only when \|z\| > 1.5 and non-overlapping: follow the sign, costs = the spread + $0.07/oz;
- per year.

**Power:** about 730 days. At the discovery size (t 2.13 over 6 years), the expected t over 3 years is about 1.5, so power is about 0.45. A fail is "not shown".

## Interpretation

- **Pass:** V2 one-shot (2024-2025), then forward.
- **Fail:** REJECTED.
