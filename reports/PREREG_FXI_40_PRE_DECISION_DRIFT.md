# PRE-REGISTRATION FXI-40: do currencies drift in the 24 hours BEFORE central-bank decisions? (2015-2020 discovery) (2026-11-21)

Written before any pre-decision window has been computed. Earlier tests covered only the move after the decision (FXF-6 Fed, FXF-7 ECB, FXI-15 FOMC first move); pre-decision windows were not tested. Literature:
- Lucca and Moench (2015), the pre-FOMC equity drift;
- Mueller, Tahbaz-Salehi and Vedolin (2017, J. Finance), FX returns and monetary-policy uncertainty: high-interest currencies earn a premium against funding currencies around FOMC announcements.

New family. V1/V2 untouched; the decay gate applies; the staleness gate is flagged (published effects often decay after publication).

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Economic | Risk-bearing ahead of a policy event is compensated: investors de-risk or hedge before it, and the risk premium is earned by those who hold risk into the event |
| Counterparty | Hedgers who pay to cut exposure before the event |
| Prediction a noise pattern would not make | The drift appears in the pre-decision window and **not** in the same clock window on ordinary days (the placebo) |

## Events and windows (frozen)

| Bank | Events | Window W |
|---|---|---|
| FOMC | 47 scheduled decisions (`data/items/cb_decisions.parquet`, 14:00 ET) | [t − 24 h, t − 1 min] |
| ECB | 48 decisions (13:45 Frankfurt) | [t − 24 h, t − 1 min] |
| BoJ | 55 decisions; the release time is uncertain | 00:00 → 00:00 UTC of the decision day (ends before the Tokyo open, so it cannot contain the release) |

**Prices:** Dukascopy 1-minute mids, 7 pairs, `detector.prepare` validity. The level at a time = the last valid mid within the previous 15 minutes. 2015-2020 only, asserted.

**Series:**
- the USD index (the mean log value of USD vs the 7 others);
- the currency index of EUR and JPY (`ccy_index`);
- the **risk basket** = mean(log AUDUSD, log NZDUSD) − mean(log USDJPY⁻¹, log USDCHF⁻¹), i.e. long AUD+NZD, short JPY+CHF.

**Placebo:** the same clock window (the same weekday rule: windows starting on Monday-Thursday, ending within the week) on all other days that are not within ±2 days of any decision of that bank.

## Tests (one-sided Welch: event vs placebo; Holm across 2)

- **T1:** FOMC window USD-index return: event < placebo (USD weakens before the Fed).
- **T2:** FOMC window risk-basket return: event > placebo.

**Pass:**
- Holm p < .05;
- the event-minus-placebo difference in the predicted direction in at least 4 of 6 years;
- the decay gate (2019 + 2020 in the predicted direction).

**Reported (descriptive, two-sided):**
- the ECB window for the EUR index and the risk basket;
- the BoJ window for the JPY index and the risk basket.
- A trade: short USD vs the 6 non-USD majors (or long the risk basket) over W. Cost per pair = the measured spread + $7 commission per round trip, about 2 bp per basket round trip.
- Per year.

**Power:** 47 events. With a window sd of about 35 bp, a 12 bp drift gives t ≈ 2.3 (power about 0.6). A fail is "not shown at this n".

## No rescue

Windows and series are frozen.
