# Historical Reconstruction — Diagnostic Dimension/Event-Type Decomposition: Pre-Registration

**Owner-directed redirect (2026-09-20)**, given in full after reviewing the robustness sweep: rather than extending to EUR next, decompose the already-frozen USD state construction to understand *what* is actually generating the 2023-2024 signal and whether 2019's own robust contradiction traces to the same component or a different one. Owner's own explicit words, binding for this work: *"Because the 2023-2024 concentration was discovered after looking at the results, we should not now invent a new model specifically designed around 2023-2024... No new weighting. No parameter tuning. No new regime definition. No changing the target because 2023 looks interesting. That preserves the integrity of the result."*

**This document governs a purely DIAGNOSTIC decomposition of an already-computed, already-frozen result — not a new hypothesis, not a re-specification.** Every number used below already exists in `usd_<year>_evidence_ledger.csv` for each of the 5 already-tested years (2019, 2021, 2022, 2023, 2024) — the same causal z-scores, computed the same way, already reported. This work only changes how those already-computed numbers are AGGREGATED for diagnostic reading, never how they were computed in the first place.

---

## 1. Dimension-level decomposition

For each of the 3 currently-populated dimensions (growth, inflation, labor — policy_expectation remains empty for the reason already disclosed at v1.11; risk_sentiment and commodity were never part of this pilot's own scope, §7 of the original pre-registration), build a SEPARATE daily decayed state using ONLY that dimension's own already-computed z-scores (identical decay half-life=10 days, identical causal neutral-band threshold=±0.25 SD — the already-frozen parameters, not retuned), for each of the 5 years, and run the identical 20-day-horizon naive-baseline test against DXY (the target measure available for all 5 years without a new download).

**Output**: the exact table the owner requested — dimension × year, each cell showing whether that dimension ALONE shows a correctly-signed, and separately whether a significantly-signed, directional result.

## 2. Event-type decomposition within each dimension

Within each dimension, further split by the already-existing, already-normalized `event_type` grouping (e.g. within inflation: CPI-family vs. PPI-family vs. PCE-family; within labor: NFP vs. unemployment-rate vs. jobless-claims vs. wages/ADP; within growth: retail-sales vs. GDP vs. ISM/PMI vs. industrial-production/housing). Grouped into a small number of pre-specified sub-families (defined by keyword, exactly as the original dimension mapping was defined — fixed before results are seen, not chosen after), scored using the identical already-computed z-scores, decay, and threshold.

## 3. State level vs. state change

A structurally distinct diagnostic, run on the already-computed daily state series (no re-scoring): in addition to the existing LEVEL-based classification (is the decayed score currently above/below the neutral band), build a CHANGE-based classification (is TODAY's score meaningfully higher/lower than YESTERDAY's, i.e. sign of the first difference of the decayed score, against its own causal expanding-window threshold) — testing whether the predictive content comes from the state's own current level or from a recent shift in it, exactly the distinction the owner drew explicitly.

## 4. Explicitly prohibited in this pass, per the owner's own instruction

No dimension, sub-family, or level/change variant is re-weighted, dropped, or combined into a "better" combined score based on what this decomposition finds. No new parameter is tuned. No new regime definition is introduced. This is read-only diagnostic work on the already-frozen 2019-2024 result — any genuinely new hypothesis this decomposition surfaces (e.g. "test inflation-only as a standalone candidate") is recorded as a candidate for a FUTURE, separately and independently pre-registered test, never smuggled into this same document's own reported result.

---

**Status**: pre-registered 2026-09-20, before `scripts/historical_reconstruction_diagnostic_decomposition.py` is run.
