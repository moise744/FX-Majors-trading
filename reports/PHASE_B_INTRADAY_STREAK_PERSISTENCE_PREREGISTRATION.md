# Phase B Pre-Registration — Intraday 5-Minute Bar Streak Persistence (EUR/USD, GBP/USD)

**Pre-registered in full before this test is run or any result is seen.** Trend-family candidate (§0.7.1 directional edge source, §0.7.3's own trend lens: "consecutive same-direction bars"). Checked against FX_H18 (`scripts/fx_h18_daily_streak_persistence_probability.py`) before writing this — FX_H18 tests only DAILY-close streaks; this is a genuinely distinct intraday-bar-level construction, matching the same daily-vs-intraday distinction already drawn as a deliberate, separate screen in the sibling MNQ program.

## 1. Mechanism — both tested with equal seriousness (§45)

**CONTINUATION**: a run of 3+ consecutive same-direction 5-minute bars reflects a genuine, still-working order or short-term momentum (e.g. an institutional order worked incrementally through the market), which should persist a little further. Named loser: a participant fading the streak expecting immediate mean-reversion. **REVERSAL**: a 3+-bar streak reflects short-term overextension among fast, reactive participants, priming a pullback once that flow exhausts. Named loser: a late momentum-follower entering after the move that mattered has already happened. This mirrors the sibling MNQ program's own repeated finding (streak constructions there consistently leaned mean-reverting) as a prior for comparison, not an assumption this result will transfer.

## 2. Construction — frozen before any result is seen

5-minute bars (`resample_5m`). Direction at bar t: `sign(close[t] - close[t-1])`, matching FX_H18's own close-to-close convention for direct methodological consistency. A streak event fires at the exact bar where a run of 3+ same-signed consecutive directions is first reached — fully causal (uses only that bar and priors, no forward confirmation required, avoiding the retrospective-confirmation trap already documented as a critical bug class in a sibling project). Forward return measured from the streak-confirmation bar's own close, signed onto the streak's own direction (positive = continuation).

## 3. Horizons and split

Primary: 15 minutes. Secondary: 60 minutes, reported regardless of outcome. Split: development 2015-2020, validation 2021-2025, matching FX_H45-48.

## 4. Pass criteria and cost

Two-gate standard: same-signed in both blocks, ideally independently significant. Net of the corpus's own real spread at the confirmation bar, in the same pass, per §0.7.2. Win rate AND magnitude both required — win rate alone is not sufficient (FX_H48's own explicit lesson).

## 5. What will NOT be done

No re-definition of the streak-length threshold (3) after seeing a result. No horizon substitution. Any independently-motivated refinement (e.g. a longer streak length) becomes a new, separately pre-registered candidate.
