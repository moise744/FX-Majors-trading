# Historical Reconstruction — Parameter-Robustness Sweep: Pre-Registration

**Direct follow-up to `USD_2023_RECONSTRUCTION_RESULTS.md` §8's own already-planned next step #2** ("the already-planned parameter-robustness sweep, run across all 5 already-tested years together, never tuned toward any single year's own result"), run now that the regime-conditioned test (`REGIME_CONDITIONED_FRESH_YEARS_RESULTS.md`) closed out inconclusively. Per RESEARCH_RULES.md §0.7, pre-registered before any sweep result is seen.

## 1. What is being tested

The original 2023 pilot fixed two parameters by engineering judgment, not tuning: the decay half-life (10 trading days) and the neutral-band threshold (±0.25 SD). Per Part I §11's own standing threshold-artifact-risk discipline (mirrored throughout this project's own sibling programs — e.g. `MNQ_CAA1`'s 12-cell grid, `XAUUSD_ARLB1`'s 8-cell grid), this sweep checks whether the already-reported results (12/12 sign-consistency in 2023; the 2022-2024 same-direction run; the 2019/2021 opposite-direction run) hold across a reasonable range around those original choices, or whether they depend on the exact parameter values originally picked.

## 2. Grid, fixed before any result is seen

- **Decay half-life**: {5, 10 (original), 20} trading days.
- **Neutral-band threshold**: {0.15, 0.25 (original), 0.40} standard deviations.
- 9 combinations total (3×3), each run across all 5 already-examined years (2019, 2021, 2022, 2023, 2024 — the same years already on record, no new years introduced), both target measures (DXY, combo — both fully available for these years already), at the 20-day horizon only (the only horizon that has shown any significant result anywhere in this program's own historical-reconstruction work so far; the other horizons are not swept, to keep this tractable and focused on the one result actually worth stress-testing).

## 3. What counts as "robust," stated in advance

The original finding is considered robust to a given parameter choice if the SIGN of the excess return (strengthening positive, weakening negative) is preserved across the grid for a given year — this mirrors the "no sign flip anywhere" bar already used for every other robustness check in this program. Significance levels are expected to vary with the grid (smaller samples per cell, different decay dynamics) and are reported but not used as the primary robustness criterion, consistent with how every prior robustness grid in this project's own sibling programs has been read (sign stability first, significance as secondary context).

## 4. Explicitly not undertaken

No parameter is chosen or reported as "the best" based on this sweep's own results — this is a robustness check on the ALREADY-REPORTED original choice, not a search for a better-looking configuration. If the original 10-day/±0.25SD choice turns out to sit outside a stable region, that is reported honestly as a limitation of the original finding, not silently patched by picking a different "better" combination.

---

**Status**: pre-registered 2026-09-19, before `scripts/historical_reconstruction_robustness_sweep.py` is run.
