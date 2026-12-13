# Phase B Pre-Registration — Spread Spike Direction (EUR/USD, GBP/USD)

**Pre-registered in full before this test is run or any result is seen.** The first EXECUTION/MICROSTRUCTURE-family candidate this round (§0.7.1 item 4 — the shortest-horizon edge source, genuinely testable on this project's own 1-minute bid/ask corpus without order-book depth it doesn't have). Checked against FX_H26 (`scripts/fx_h26_extreme_move_spread_conditioning_probability.py`) first — FX_H26 conditions an ALREADY-DEFINED extreme price move on the spread level prevailing at that event; this instead uses the spread spike ITSELF as the primary trigger, a genuinely different construction. A sibling MNQ/XAU-USD program has already run a closely analogous construction on its own instruments (spread-spike-direction), finding decisive gross statistical significance but rejection on realistic cost via a structurally ENDOGENOUS mechanism (the event's own definition — an abnormally wide spread — is mechanically the same condition that makes it expensive to trade). This test checks whether that same shape replicates on FX, not assumed in advance.

## 1. Mechanism — both tested with equal seriousness (§45)

**REVERSAL account**: a sudden spread widening reflects a temporary liquidity air-pocket (market makers pulling back, momentary order-flow imbalance) that normalizes shortly after, with price reverting toward its pre-spike level. Named loser: a participant trading INTO the spike, at the worst available price, right before conditions normalize. **CONTINUATION account**: the spread widening reflects genuine new information causing market makers to reprice defensively ahead of a real directional move, which continues once liquidity normalizes. Named loser: a liquidity provider caught flat-footed by the informational content behind the spike.

## 2. Construction — frozen before any result is seen

5-minute bars (`resample_5m`). Causal spread z-score: the bar's own mean spread, z-scored against a trailing 20-trading-day rolling distribution (shift(1) before rolling, no lookahead). Spike event: top decile of the spread z-score. Direction: `sign(close[t] - open[t])` of the spike bar itself. Forward return from the spike bar's own close, signed onto that direction (positive = continuation).

## 3. Horizons, cost, and split

Primary: 15 minutes. Secondary: 60 minutes, reported regardless of outcome. Net-of-cost tested in BOTH directions explicitly from the start (continuation-signed and fade-signed), given the established lesson from FX_H47/49 that the economically-relevant direction depends on the gross finding's own sign, not assumed in advance — reported both ways this time rather than requiring a second pass. Split: development 2015-2020, validation 2021-2025, matching FX_H45-49.

## 4. Pass criteria

Two-gate standard: same-signed in both blocks, ideally independently significant, on win rate AND magnitude (§0.7.2 — win rate alone is not sufficient, FX_H48's own lesson). If the gross finding is real but net-of-cost fails in both directions due to the spike-defines-the-cost mechanism (as found on the sibling program), this is reported explicitly as a structurally endogenous cost problem, distinct from an ordinary magnitude/power limitation (FX_H45 vs. FX_H47/49's own already-established distinction on this project).

## 5. What will NOT be done

No re-definition of the spike threshold (top decile) or z-score window (20 days) after seeing a result. No horizon substitution. Any independently-motivated refinement (e.g. a leading rather than concurrent spread measure, to test whether the endogenous-cost problem can be structurally avoided) becomes a new, separately pre-registered candidate.
