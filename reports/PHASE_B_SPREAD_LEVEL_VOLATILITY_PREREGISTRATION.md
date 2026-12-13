# Phase B Pre-Registration — Real Spread Level → Forward Realized Volatility (EUR/USD, GBP/USD)

**Pre-registered in full before this test is run or any result is seen.** A second MAGNITUDE-ONLY candidate (§0.7.1 item 3), genuinely distinct from FX_H52 (volume-based Fano factor) — this uses the corpus's own REAL bid/ask spread level directly, a genuine data advantage this project has that a sibling OHLC-only program does not. Also distinct from FX_H26 (conditions an already-defined extreme MOVE on spread level) and FX_H50/51 (spread SPIKE as a directional trigger) — this tests spread LEVEL as a standalone forward-volatility predictor, never before tried on this project.

**Explicitly Question A (magnitude) only, per §24/§76/§101 — makes no directional claim.**

## 1. Mechanism, stated before testing — genuinely uncertain in advance, both tested equally

**LEADING account**: an elevated spread reflects market-maker uncertainty and thin liquidity provision, conditions that plausibly persist and precede continued elevated volatility. **REACTIVE/MEAN-REVERTING account**: an elevated spread is instead a REACTION to volatility that has already occurred (market makers widening defensively after a shock), and as conditions normalize both spread and volatility fall together — in which case elevated spread would predict LOWER, not higher, forward volatility as the shock passes. Both directions are genuinely plausible and tested with equal seriousness — no assumption in advance, unlike FX_H52 where the sibling program's own prior strongly favored one direction.

## 2. Construction — frozen before any result is seen

5-minute bars (`resample_5m`). Spread LEVEL: the bar's own mean spread directly (no z-scoring against a rolling window this time — testing the raw level relationship first, since this is a first, exploratory pass at this specific classifier; terciled within each block separately, matching FX_H52's own convention). Target: forward realized volatility (std of 1-minute log returns over the horizon, from the underlying 1-minute corpus), identical construction to FX_H52's own `build_forward_realized_vol`.

## 3. Horizons and split

Primary: 60 minutes. Secondary: 15 minutes, reported regardless of outcome. Split: development 2015-2020, validation 2021-2025, matching FX_H45-52.

## 4. Pass criteria

Two-gate standard: HIGH-spread tercile's own forward realized volatility must differ from LOW-spread tercile's, significantly, in the SAME direction in both blocks (difference test, block-bootstrap) — direction not specified in advance per §1. No cost check required (magnitude classifier, not a directional trading signal).

## 5. What will NOT be done

No z-scoring or normalization window introduced after seeing a raw-level result that looks weak. No horizon substitution. Any refinement (e.g. a causal z-scored version, if the raw level shows a real but noisy relationship) becomes a new, separately pre-registered candidate.
