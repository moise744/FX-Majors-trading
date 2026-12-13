# PRE-REGISTRATION FXI-43: the euro strengthens in the 24 hours before ECB decisions, one-shot V1 test 2021-2023 (2026-11-21)

**Origin (post hoc, disclosed):** in FXI-40 (RESEARCH_RULES.md 6.93), the ECB pre-window was reported descriptively only. EUR index +6.82 bp vs placebo +0.59, two-sided p .096, event − placebo positive in 5/6 years (+2.6 / +8.7 / +18.2 / +4.8 / +6.5 / 0.0). Not a pre-registered hypothesis, so it is tested once on V1 (the ECB pre-window family has not been computed on 2021+).

Note: the sign is opposite to "the deciding currency weakens" (the pre-FOMC USD), so no single risk-premium story covers both. **Mechanism UNRESOLVED.**

## Rules (frozen; `scripts/fxi_40_pre_decision_drift.py` code unchanged, FX_YEARS=2021-2023, ECB/EUR line)

- **Events:** ECB monetary-policy decisions 2021-2023 (`cb_decisions.parquet`; about 24).
- **Window:** [t − 24 h, t − 1 min].
- **Series:** the EUR index (vs the 7 others).
- **Placebo:** the same 13:44 Frankfurt end on Tue-Fri, excluding ±2 days of an ECB decision.

## Test

- **Primary:** event − placebo > 0, one-sided Welch p < .05.
- **Also required:**
  - the event mean > the placebo mean in at least 2 of 3 years;
  - FXCM with the same sign.

**Power:** about 24 events, sd about 23 bp. At the discovery difference (6.2 bp), t ≈ 1.3, power about 0.35. A fail is "not shown".

## Interpretation

- **Pass:** a forward test (F8), then V2 one-shot.
- **Fail:** REJECTED; the ECB pre-window family is closed.

V1 is spent for the ECB pre-window family after this run.
