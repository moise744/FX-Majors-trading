# PRE-REGISTRATION F10 (forward): USD/JPY falls 07:00 → 09:55 JST on Japanese weekday holidays (2026-11-21)

**Record:**
- FXI-59 post hoc (2015-2020: −4.8 vs −0.8 bp);
- **FXI-60 V1 2021-2023 PASS** (−5.5 vs +1.0, p .0001, 3/3 years, both sources);
- **FXI-61 V2 2024-2025** right sign but n.s. (−3.4 vs +0.1, p .16, n 27; both years HOL < ORD; FXCM has no 2024-2025 bars).

The mechanism is consistent with gotobi (no Tokyo fix → no importer USD demand).

## Rule (frozen)

- **Every Japanese weekday holiday from 2026-12-01:** r = log(mid 09:55 / mid 07:00) JST (first valid minute within 20 minutes), Dukascopy + FXCM.
- **Test:** mean r(HOL) < mean r(ORD), where ORD = non-gotobi Tokyo business days; one-sided Welch.

## Checkpoints

| Checkpoint | Holidays | α | Notes |
|---|---|---|---|
| 1 | About 30 (about 2 years) | .02 | Futility: stop if HOL ≥ ORD |
| 2 | About 60 (about 4 years) | .04 | — |

## Engineering (before any money)

The real spread at 07:00 JST (22:00/23:00 UTC, near the daily rollover, often wider), broker swap at rollover, and order execution.
