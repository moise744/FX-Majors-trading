# PRE-REGISTRATION FXI-42: does the dollar weaken in the 24 hours before the US jobs (NFP) and inflation (CPI) reports? (2015-2020 discovery) (2026-11-21)

Written before any pre-NFP or pre-CPI window has been computed.

**Motivation:**
- Theory: Savor and Wilson (2013, "How much do investors care about macroeconomic risk?") find a premium for bearing risk into scheduled macro announcements (CPI, unemployment/payrolls, FOMC).
- Our related evidence: the pre-FOMC USD weakness (FXI-40 pass, FXI-41 V1 near-miss).

This is a **separate event family**, motivated by the theory, not by re-mining the FOMC windows. Its V1 windows (2021-2023 NFP/CPI) are untouched. The decay gate applies.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Economic | Holding USD exposure into a high-impact US release carries jump risk. Hedgers cut long-USD risk before it, and the risk bearer is paid on average (a pre-announcement premium) |
| Counterparty | Hedgers / de-risking positions before the release |
| Prediction a noise pattern would not make | USD weakness in the 24 h before the release and **not** in the same clock window on ordinary days; the same sign as the FOMC result |

## Events and windows (frozen)

- **Events:**
  - NFP: 72 release dates 2015-2020;
  - CPI: 72 release dates;
  - both at 08:30 ET (actual times from `data/items/us_calendar_actual.parquet` joined to the calendar ids).
- **Window:** [t − 24 h, t − 1 min].
- **Series:** the USD index (vs the 7 majors), Dukascopy 1-minute mids. The level at a time = the last valid mid within the previous 15 minutes. 2015-2020 only, asserted.
- **Placebo:** windows ending 08:29 New York on Tue-Fri, excluding days within ±1 day of any NFP, CPI or FOMC event.

## Tests (one-sided Welch: event < placebo; Holm across 2)

- **T1:** NFP.
- **T2:** CPI.

**Pass (per test):**
- Holm p < .05;
- the event − placebo difference negative in at least 4 of 6 years;
- the decay gate (2019 + 2020 < 0);
- FXCM second source with the same sign and p < .10.

**Reported:**
- the trade: short the USD basket over the 24 h, net of 2 bp;
- per pair;
- events with an FOMC inside the window flagged;
- per year.

**Power:** 72 events each. With a window sd of about 30 bp, a 10 bp drift gives t ≈ 2.8 (power about 0.8).

## If a test passes

A one-shot V1 test (2021-2023, about 36 events each), pre-registered before it is run.

## No rescue

The window, series, placebo and test are frozen.
