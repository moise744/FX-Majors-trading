# PRE-REGISTRATION FXI-47: do pre-fix moves reverse after the daily London 4 pm fix on ordinary days? (2015-2020 discovery) (2026-11-21)

Written before any daily-fix window has been computed. Earlier work covered month-end fixes only (FXI-18/19, with V1 used for those post-hoc patterns); ordinary days were not tested. Literature: Evans, O'Neill, Rime and Saakvitne (2018, JF), "Fixing the fix?": pre-fix price changes reverse after the fix, on all days, larger at month-end. New family (non-month-end days). V1/V2 untouched for it; the decay gate applies.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Economic | Dealers who must fill client fix orders at the 16:00 benchmark pre-hedge in the minutes before it, pushing the price; after the fix the pressure ends and the price partly reverts |
| Counterparty | The fix-order clients (corporates, asset managers) who pay the benchmark rate regardless of the price |
| Prediction a noise pattern would not make | A reversal after 16:00 London, larger when the pre-fix move is larger |

## Definitions (frozen)

- **Instruments:** 7 USD majors, Dukascopy 1-minute mids, validity. The level at a time = the last valid mid within the previous 5 minutes. 2015-2020 only.
- **Days:** London business days (Mon-Fri), **excluding** the last 2 and the first 1 business days of each month (the month-end family).
- **Moves:**
  - pre = log mid(15:57 London) − log mid(15:30 London);
  - post = log mid(17:00 London) − log mid(16:03 London);
  - in bp.
- **Daily reversal return:** R_d = the mean over pairs of −sign(pre) × post.

## Tests (Holm across 2)

- **T1:** mean R_d > 0, one-sided Newey-West (5 lags).
- **T2 dose:** using the pair's causal top tercile of \|pre\| (from the prior 60 days), the mean reversal of top-tercile cases > the mean of bottom-tercile cases, one-sided Welch.

**Pass:**
- Holm p < .05;
- R_d > 0 in at least 4 of 6 years;
- the decay gate (2019 + 2020 > 0).

**Reported:**
- the trade: fade the top-tercile pre moves, enter at 16:03 at the bid/ask, exit at 17:00 at the opposite side, minus $7 commission;
- per pair;
- per year.

**Power:** about 1,300 days × 7 pairs.

## No rescue

The windows, terciles and day exclusions are frozen.
