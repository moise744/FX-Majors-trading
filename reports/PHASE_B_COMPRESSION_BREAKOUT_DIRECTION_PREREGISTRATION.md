# Phase B Pre-Registration — Range Compression → Directional Breakout (EUR/USD, GBP/USD)

**Pre-registered in full before this test is run or any result is seen.** Genuinely distinct mechanism family from FX_H45/46 (session-transition) — targets the VOLATILITY lens of §0.7.3's own Phase B family list, and the CONDITIONAL/magnitude-behavioral edge sources (§0.7.1). This program's own prior history (FX_H5/FX_H17) already established volatility/range persistence as a real, robust MAGNITUDE finding — this test asks the separate, not-yet-tested DIRECTIONAL question: does the breakout from a compressed range have a genuine directional bias, or is direction at that moment pure coin-flip (magnitude predictable, direction not)?

## 1. Mechanism — both tested with equal seriousness (§45, name the loser)

**CONTINUATION account**: a compressed range reflects indecisive, two-sided positioning; the first clear directional break attracts trend-following/breakout participants, creating self-reinforcing continuation. Named loser: a participant who faded the breakout expecting range-bound conditions to persist. **FAILURE/REVERSAL account**: a breakout from compression is a classic "fakeout" — the initial move consumes nearby stop-loss liquidity, then reverses once que exhausts, consistent with widely-cited retail TA lore about false breakouts. Named loser: a breakout-following participant entering late, after the move that mattered has already happened.

## 2. Construction — frozen before any result is seen

5-minute bars (reusing `resample_5m`). Rolling 20-bar range (max high − min low over the trailing 20 bars, ~100 minutes), causal. Compression threshold: bottom decile of that rolling-range statistic, computed against a trailing 20-trading-day distribution (causal, no lookahead — the threshold at bar t uses only data strictly before t). A compression event is flagged when the rolling range first drops into the bottom decile. Breakout event: the first subsequent bar whose close exceeds the compression window's own high or low (direction = which side broke). Forward return measured from the breakout bar's own close, signed onto the breakout's own direction (positive = continuation, negative = reversal/failure).

## 3. Horizons and split

Primary: 15 minutes (3 bars — a short enough horizon that a genuine breakout-continuation or fakeout-reversal pattern, if real, should already be visible; matches this program's own prior FX_H5/17 convention of testing breakout dynamics at short horizons before longer ones). Secondary: 60 minutes, reported regardless of outcome. Split: development 2015-2020, validation 2021-2025, chronological, matching FX_H45/46.

## 4. Pass criteria and cost

Two-gate standard: same-signed in both blocks, ideally independently significant. Net of the corpus's own real spread at the breakout bar, reported in the same pass per §0.7.2.

## 5. What will NOT be done

No re-definition of the compression window (20 bars) or threshold (bottom decile) after seeing a result. No horizon substitution. Any independently-motivated refinement becomes a new, separately pre-registered candidate.
