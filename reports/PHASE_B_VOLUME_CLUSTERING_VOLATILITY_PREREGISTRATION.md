# Phase B Pre-Registration — Volume Clustering Ratio → Forward Realized Volatility (EUR/USD, GBP/USD)

**Pre-registered in full before this test is run or any result is seen.** The first MAGNITUDE-ONLY (§0.7.1 item 3) candidate tested this round — every prior FX_H45-51 screen targeted direction. Checked against FX_H5 (`scripts/fx_h5_compression_expansion.py`) first: FX_H5 tests RANGE-based compression/expansion persistence (a price-level construction), already established as real (§0.5.4). This candidate is a structurally different, activity/volume-based construction — the Fano factor (variance-to-mean ratio) of trading volume, mirroring an already-validated classifier on a sibling MNQ/XAU-USD program (found there to be only ~10% redundant with an analogous range-persistence classifier, i.e. genuinely incremental information, not a restatement).

**Explicitly Question A (magnitude) only, per §24/§76/§101 — makes no directional claim and must never be restated as one.**

**Data-source disclosure (§23)**: this corpus's own volume is Dukascopy's own tick-count-derived proxy, broker-specific, not a centralized FX tape — labeled `OHLC+volume(broker-specific)` per this project's own standing convention, never treated as equivalent to a consolidated-market volume figure.

## 1. Mechanism, stated before testing

Both HIGH-clustering (bursty, self-exciting order arrival — a near-critical Hawkes-process-style account, already validated on the sibling program) and LOW-clustering (calm, steady flow) regimes are tested for their own relationship to forward realized volatility, direction of the relationship not assumed in advance — though the sibling program's own prior strongly favors HIGH-clustering predicting LARGER forward volatility (a burst of unusually clustered activity signals continued, not merely momentary, turbulence).

## 2. Construction — frozen before any result is seen

5-minute bars (`resample_5m`). Causal trailing 30-bar clustering ratio: `Var(volume) / Mean(volume)` over the trailing 30 bars (a discrete-time Fano factor), computed with `shift(1)` so bar t's own ratio uses only strictly-prior bars. Target: forward realized volatility, computed as the standard deviation of 1-minute log returns over the forward horizon window (using the underlying 1-minute corpus, not the 5-minute resample, for a genuine sub-bar realized-vol estimate). Terciled within each block separately (a standard, already-established convention on this project for magnitude-classifier tests).

## 3. Horizons and split

Primary: 60 minutes forward realized volatility. Secondary: 15 minutes, reported regardless of outcome. Split: development 2015-2020, validation 2021-2025, matching FX_H45-51.

## 4. Pass criteria

Two-gate standard: HIGH-clustering tercile's own forward realized volatility must exceed LOW-clustering tercile's own, significantly, in BOTH blocks (difference test, block-bootstrap). No cost check required — this is a magnitude/context classifier, not itself a directional trading signal; if it clears both gates it becomes available as a conditioning variable for a future, separately pre-registered directional screen (mirroring exactly how the sibling program used its own analogous classifier).

## 5. What will NOT be done

No re-definition of the clustering window (30 bars) after seeing a result. No horizon substitution. No premature directional claim from a magnitude finding (§76's own standing discipline, reiterated).
