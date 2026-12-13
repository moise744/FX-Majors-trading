# PRE-REGISTRATION F9 (forward): the GLD premium predicts gold over the next 5 days (2026-11-21)

**Origin:**
- FXI-49 post-hoc 5-day result (2015-2020: t 2.13);
- **FXI-50 V1 2021-2023 PASS** (+6.3 bp/z, t 1.88, 3/3 years);
- **FXI-51 V2 2024-2025 FAIL** (+1.1, t 0.15; 2025 negative).

One of the two required held-out passes. Not an edge.

## Rule (frozen; FXI-50 construction)

- **Signal:** z of the GLD 4:15 pm premium vs the prior 60 rows, known from 09:30 NY on the next day.
- **Outcome:** gold 09:30 d+1 → 09:30 d+6.
- **Test:** the regression with the prior 24 h return as a control, z coefficient > 0, HAC (10 lags).
- **Data:** the GLD premium must be captured forward by a terms-compliant route: the daily archive file downloaded at each checkpoint (local use only; redistribution prohibited).

## Checkpoints

| Checkpoint | Days | α | Notes |
|---|---|---|---|
| 1 | About 500 (December 2028) | .02 | Futility: stop if the coefficient ≤ 0 |
| 2 | About 1,000 (December 2030) | .04 | — |
