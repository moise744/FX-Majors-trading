# PRE-REGISTRATION F12 (forward): the GLD premium predicts AUD/USD over the next 5 days (2026-11-22)

**Record:**
- FXI-68 discovery 2005-2014: +7.97 bp/z, t 2.36, p .009, 7/10 years;
- held-out 2015-2025 one-shot: +4.61 bp/z, t 1.54, p .062 (pre-set bar .10), 7/11 years → PASS (weak).

Same signal family as F9 (gold) and F11 (silver).

## Rule (frozen)

- The `engine.gld_premium.zscore` signal.
- Outcome: AUDUSD (Dukascopy mid at 12:00 NY, FRED noon as a check) noon d+1 → noon d+6.
- Control: noon d → noon d+1.
- Test: z coefficient > 0, HAC (10 lags).

## Checkpoints

| Checkpoint | Days | α | Notes |
|---|---|---|---|
| 1 | About 500 (December 2028) | .05 | Futility if the coefficient ≤ 0 |
| 2 | About 1,000 (December 2030) | .05 | — |

## Economics

The expected trade value is small (about +7 bp per 5-day trade held out). F12 mainly tests the signal family; F11 (silver) is the money candidate.
