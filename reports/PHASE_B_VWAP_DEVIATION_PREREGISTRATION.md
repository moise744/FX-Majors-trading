# Phase B Pre-Registration — Intraday VWAP Deviation (EUR/USD, GBP/USD)

**Pre-registered in full before this test is run or any result is seen.** A genuinely fresh price-structure-family candidate (§0.7.3's own explicitly-named "distance from VWAP" item) — checked against all 44 existing FX_H hypotheses (`scripts/fx_h*.py` filenames) before writing this: none test VWAP distance in any form. Distinct from FX_H4 (prior-day breakout acceptance/rejection, a level-crossing construction) and FX_H12 (prior-week level breakout) — VWAP is a continuously-updating volume-weighted reference, not a static level.

## 1. Mechanism — both tested with equal seriousness (§45)

**REVERSION account**: VWAP is a standard institutional execution benchmark; VWAP-slicing algorithms are structurally incentivized to lean against extreme deviations (buying below VWAP, selling above) to keep a parent order's own average fill near VWAP — a genuine, named structural flow. Named loser: a participant chasing an extended move away from VWAP, entering late. **CONTINUATION account**: a large deviation instead reflects a genuine, still-unfolding directional imbalance that VWAP-benchmarked flow has not yet absorbed. Named loser: a participant fading the deviation expecting mean-reversion that does not, on average, materialize.

## 2. Construction — frozen before any result is seen

5-minute bars (reusing `resample_5m`). Causal intraday VWAP: cumulative (typical price × volume) / cumulative volume, reset daily at 00:00 UTC (FX's own nearest analogue to a session boundary, given continuous trading — disclosed as an engineering-judgment convention, not a validated session definition). Deviation at bar t: `close[t] - VWAP[t]`, z-scored against a trailing 20-trading-day rolling distribution of that same deviation statistic (causal, no lookahead). Extreme event: top or bottom decile of the z-scored deviation. Forward return measured from the event bar's own close, REVERSION-signed: `-sign(deviation) * forward_return` (positive value = reversion confirmed, i.e. price moved back toward VWAP).

## 3. Horizons and split

Primary: 15 minutes. Secondary: 60 minutes, reported regardless of outcome. Split: development 2015-2020, validation 2021-2025, matching FX_H45/46/47.

## 4. Pass criteria and cost

Two-gate standard: same-signed in both blocks, ideally independently significant. Net of the corpus's own real spread at the event bar, in the same pass, per §0.7.2.

## 5. What will NOT be done

No re-definition of the VWAP reset boundary or the 20-day z-score window after seeing a result. No horizon substitution. Any independently-motivated refinement becomes a new, separately pre-registered candidate.
