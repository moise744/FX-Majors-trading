# PRE-REGISTRATION FXI-44: the euro before ECB decisions, second one-shot held-out test, V2 2024-2025 (2026-11-21)

**Origin:**
- FXI-40 (2015-2020, descriptive): +6.8 vs +0.6 bp, 5/6 years.
- **FXI-43 V1 2021-2023 PASS:** EUR index +11.16 bp vs placebo −1.62, one-sided p about .016, 2/3 years; FXCM +11.17 vs −1.12; median +8.2; 67% positive; +5.7 without the 3 largest.

The pattern is post hoc with mechanism UNRESOLVED, so the anomaly rule applies (§14.4 analogue): **a second held-out pass is required**. Written before any 2024+ ECB pre-window has been computed. V3 (2026) stays sealed.

## Rules (frozen; `scripts/fxi_40_pre_decision_drift.py` unchanged, FX_YEARS=2024-2025, the ECB/EUR line)

- **Events:** ECB decisions 2024-2025 (about 16).
- **Window, series and placebo:** as in FXI-43.

## Test

- **Primary:** event − placebo > 0, one-sided Welch p < .05.
- **Also required:**
  - the event mean > the placebo mean in both years;
  - FXCM with the same sign.

**Power:** about 16 events. At the V1 difference (12.8 bp, sd about 27), t ≈ 1.9, power about 0.6; at the discovery difference, about 0.25.

## Interpretation

- **Pass:** two held-out passes, so **SUPPORTED (statistical)**. Next: an engineering study (entry/exit timing, costs, trade size) and a forward test F8 before any real money.
- **Fail:** status stays "one held-out pass only" and goes to a forward test F8 (no third look at history).

V2 is spent for this family after this run.
