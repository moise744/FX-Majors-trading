# PRE-REGISTRATION F7 (forward): the dollar weakens in the 24 hours before scheduled FOMC decisions (2026-11-21)

**Origin:** FXI-40 discovery PASS (2015-2020: −13.7 bp vs placebo, 6/6 years, both sources) → FXI-41 V1 2021-2023 FAIL as pre-registered (−8.5 bp vs +0.4, p .072; FXCM p .050; 2 of 3 years). The same sign at about 60% of the size. V2 (2024-2025) stays untouched and is **not** used to rescue this family.

## Rule (frozen; `scripts/fxi_40_pre_decision_drift.py` construction)

- **Events:** every scheduled FOMC decision from 2026-12-01, with the time from the Fed calendar the collector stores.
- **Window:** [t − 24 h, t − 1 min].
- **Measure:** the USD index (mean log value of USD vs EUR, JPY, GBP, CHF, CAD, AUD, NZD), Dukascopy 1-minute mids; FXCM as the second source.
- **Placebo:** the same 13:59 New York end on Tue-Fri, excluding ±2 days of a decision.

## Checkpoints (the only looks; one-sided Welch, event − placebo < 0)

| Checkpoint | Events | α | Notes |
|---|---|---|---|
| 1 | About 24 (December 2029) | .02 | Futility: stop if the event mean is ≥ 0 |
| 2 | About 40 (December 2031) | .04 | — |

**Power:** low at the V1 size (about 0.25-0.45). A forward fail at this n is "not shown".

## No peeking

Prices for the windows are downloaded only at the checkpoints.
