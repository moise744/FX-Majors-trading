# Phase B Pre-Registration — Lagged Spread Spike Direction (EUR/USD, GBP/USD)

**Pre-registered in full before this test is run or any result is seen.** Explicitly NOT a rescue of FX_H50 (its own classification — statistical existence confirmed, tradability rejected in both directions — is unchanged regardless of this result, §0.7/§87 no post-hoc rescue). This is the specific, independently-motivated follow-up FX_H50's own pre-registration flagged in advance: does the same reversal signal survive if the entry is delayed one bar past the spike itself, avoiding the endogenous inflated-spread cost that rejected FX_H50 in both directions? Mirrors an analogous refinement already tried on a sibling program (lagged-spread-conditioning of a breakout candidate).

## 1. Mechanism — unchanged from FX_H50, reversal account only (already confirmed direction)

FX_H50 already established, decisively, that the spike bar's own direction tends to reverse. This screen asks a genuinely different question: does that reversal tendency persist far enough into the FOLLOWING bar (where the spread has plausibly begun normalizing) that a delayed entry could capture it economically? Named loser: unchanged from FX_H50 (a participant trading into the spike itself, at the worst price).

## 2. Construction — frozen before any result is seen

Identical event detection to FX_H50 (`build_events`, top-decile spread z-score, direction = sign(close-open) of the spike bar). The only change: entry is delayed to the CLOSE of the bar immediately FOLLOWING the spike bar (not the spike bar's own close), using that following bar's own real spread as the cost basis, not the spike bar's own inflated one. Forward return measured from that entry point, fade-signed (betting against the spike bar's own original direction, since FX_H50 already confirmed reversal is the real-world direction).

## 3. Horizons, cost, and split

Primary: 15 minutes from the delayed entry point. Secondary: 60 minutes, reported regardless of outcome. Net-of-cost uses the FOLLOWING bar's own real spread (the actual entry cost under this delayed-entry design), not the spike bar's own. Split: development 2015-2020, validation 2021-2025, matching FX_H45-50.

## 4. Pass criteria

Two-gate standard: same-signed in both blocks, ideally independently significant, on win rate AND magnitude. If gross magnitude has decayed materially from FX_H50's own concurrent-entry figures by the time one bar has passed, that is itself the expected, informative answer (a genuinely reversion-decaying signal, consistent with FX_H50's own liquidity-air-pocket mechanism) — reported honestly either way, not treated as a disappointment requiring further delay-window tuning.

## 5. What will NOT be done

No sweep of delay length (1 bar, 2 bars, ...) searching for one that works — 1 bar is the single, pre-specified delay tested. No re-definition of the spike threshold. Any further delay-length variant becomes a new, separately pre-registered candidate.
