# PRE-REGISTRATION FXI-41: the dollar weakens in the 24 hours before FOMC decisions — one-shot V1 test, 2021-2023 (2026-11-21)

**Origin:** FXI-40 T1 passed discovery (RESEARCH_RULES.md 6.93):
- Dukascopy: −13.7 bp vs placebo +0.2, Holm .003, 6/6 years, decay gate passed;
- FXCM: −13.3 vs +1.1, p .0007, 6/6 years;
- median −11.2 bp; 67% of events negative; all 7 pairs in the direction;
- without the 5 most negative events: −6.9.

This was a pre-registered hypothesis from the literature (Lucca-Moench 2015; Mueller et al. 2017), not post hoc. Written before any 2021+ pre-FOMC window has been computed. V1 is spent for this family after this run.

## Rules (frozen; FXI-40 code unchanged: `scripts/fxi_40_pre_decision_drift.py` with FX_YEARS=2021-2023)

- **Events:** scheduled FOMC decisions 2021-2023 (`cb_decisions.parquet`, 14:00 ET; about 24).
- **Window:** [t − 24 h, t − 1 min].
- **Series:** the USD index (vs the 7 majors), Dukascopy 1-minute mids.
- **Placebo:** the same 13:59 New York clock end on Tue-Fri, excluding ±2 days of an FOMC decision.

## Test

- **Primary:** event − placebo < 0, one-sided Welch p < .05.
- **Also required:**
  - the event mean < 0;
  - the event-minus-placebo difference negative in at least 2 of 3 years;
  - **FXCM** with the same sign and p < .10.

**Reported:**
- the trade: short the USD basket over the 24 h, net of 2 bp;
- per year;
- per pair.

**Power:** about 24 events. At the discovery size (−13.7 bp, sd about 28), t ≈ 2.4, power about 0.65. At half the size, power about 0.25.

## Interpretation (stated now)

- **Pass:** the first effect in this programme to survive held-out years. Next:
  - V2 2024-2025 (about 16 events) as a second one-shot;
  - an engineering study (entry/exit timing, which pairs, costs at real brokers, the event calendar);
  - a forward test F7 from 2026-12-01.

  Still small: 8 events a year at about +0.12% each is about +1%/yr on the position size, so it is a modest add-on, not an income engine.
- **Fail:** REJECTED (V1); the 2015-2020 drift was period-specific.

## No rescue

The window, series, placebo and test are frozen.
