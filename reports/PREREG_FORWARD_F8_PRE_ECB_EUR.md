# PRE-REGISTRATION F8 (forward): the euro strengthens in the 24 hours before ECB monetary-policy decisions (2026-11-21)

**Origin:**
- FXI-40 descriptive 2015-2020: +6.8 vs +0.6 bp;
- **FXI-43 V1 2021-2023 PASS:** +11.2 vs −1.6, p about .016, FXCM agrees;
- **FXI-44 V2 2024-2025 FAIL:** −2.9 vs +1.9, n 14.

One held-out pass out of the two required: not an edge. Mechanism UNRESOLVED.

## Rule (frozen; FXI-40 construction)

- **Events:** every ECB monetary-policy decision from 2026-12-01 (times from the collector's ECB schedule).
- **Window:** [t − 24 h, t − 1 min].
- **Series:** the EUR index vs the 7 others, Dukascopy (FXCM where available).
- **Placebo:** windows ending 13:44 Frankfurt on Tue-Fri, excluding ±2 days of a decision.

## Checkpoints (one-sided Welch, event − placebo > 0)

| Checkpoint | Events | α | Notes |
|---|---|---|---|
| 1 | About 24 (early 2030) | .02 | Futility: stop if the event mean ≤ the placebo mean |
| 2 | About 40 (2032) | .04 | — |

## No peeking

Prices are downloaded only at the checkpoints.
