# FX_H49 × FX_H52 — Clustering-Ratio Conditioning

**Pre-registered before this test is run or any result is seen.** A genuinely new, independently-motivated combination (not a rescue of either already-closed candidate, §0.7/§87) — pairs FX_H52's own already-validated volume-clustering-ratio classifier (PROMISING/EXPLORATORY magnitude, decisive 8/8-cell pass) as a conditioning variable on FX_H49's own already-confirmed streak-reversal event population (cleanest two-gate pass this program has produced, cost-rejected by ordinary magnitude). Directly motivated by the owner's own "what can we do to get strategy?" question: if the volume-clustering regime discriminates a sub-population where the reversal edge is genuinely larger, that sub-population might clear cost even without any execution refinement.

## 1. Mechanism, stated before testing

Two plausible, competing accounts, both tested with equal seriousness: **HIGH-clustering favors a stronger reversal** — a streak occurring during a bursty, self-exciting (already-validated via FX_H52 to predict continued turbulence) regime is more likely to represent a genuine short-term overextension that snaps back hard once the burst subsides. **LOW-clustering favors a stronger reversal** — a streak occurring during a calm, orderly regime is more likely to reflect a genuine, if temporary, directional push that the market corrects cleanly once it ends, whereas a streak occurring amid already-chaotic activity might just be more noise, with no clean reversion pattern.

## 2. Construction — frozen before any result is seen

Reuses FX_H49's own frozen streak-confirmation event population and fade-direction gross return exactly (`build_streak_events`, `forward_fade_return`, unchanged). Reuses FX_H52's own frozen clustering-ratio computation exactly (`build_clustering_ratio`, unchanged — the causal, trailing-30-bar Var(volume)/Mean(volume) Fano factor). Each streak event is tagged with its own clustering-ratio value at the confirmation bar; terciled within each block separately (matching FX_H52's own convention). Fade-direction gross AND full-market-order-cost-net return tested independently within each tercile.

## 3. Horizons and split

Primary: 15 minutes. Secondary: 60 minutes, reported regardless of outcome. Split: development 2015-2020, validation 2021-2025, identical to FX_H49/FX_H52.

## 4. Pass criteria

Two-gate standard applied WITHIN the identified tercile: same-signed, ideally independently significant, in both blocks, net of the FULL market-order cost (the already-established, most conservative convention — if a sub-regime cannot clear even the more generous half-cost or zero-cost scenarios from the Stage 2 passive-execution test, it is certainly not viable). If neither extreme tercile shows a materially different (larger) edge than the pooled FX_H49 result, or if the ordering flips between blocks (the recurring non-generalizing pattern this program has documented for several other conditioning attempts), this is reported honestly as a NULL for the discrimination hypothesis — not escalated or rescued.

## 5. What will NOT be done

No re-definition of the tercile boundaries after seeing a result. No horizon substitution. No further conditioning variable stacked on top if this one fails — a failed discrimination attempt here does not by itself justify trying a third or fourth conditioning variable on the same base candidate without a fresh, independent motivation.
