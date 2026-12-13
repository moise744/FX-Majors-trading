# PRE-REGISTRATION F11 (forward): the GLD 4:15 pm premium predicts silver over the next 5 days (2026-11-21)

**Record:**
- FXI-67 discovery 2006-2014: +24.3 bp/z, t 2.48, p .007, 8/9 years;
- **held-out 2015-2025 one-shot PASS:** +19.8 bp/z, t 2.58, p .005, 9/11 years (2024 +31.8, 2025 +20.8);
- FXENG-6 with full costs: the signal beats the no-signal baseline by +55 (long) / +61 (short) bp; $10k position about +$500/yr, 14/20 years positive, max DD −$4.1k.

**Status: SUPPORTED (statistical, discovery + one held-out era).** Not deployed: forward test first.

## Rule (frozen)

- z = (GLD premium − the mean of the prior 60 rows) / the sd of the prior 60 rows, from the SPDR archive (downloaded at each checkpoint; local use only).
- Outcome: silver mid 09:30 NY d+1 → 09:30 NY d+6, with the prior 24 h silver return as a control.
- Test: z coefficient > 0, HAC (10 lags).
- Trade version: \|z\| > 1.5 → follow the sign for 5 days, non-overlapping, at the real spread + financing.

## Checkpoints

| Checkpoint | Days | α | Notes |
|---|---|---|---|
| 1 | About 500 (December 2028) | .05 | Futility: stop if the coefficient ≤ 0 |
| 2 | About 1,000 (December 2030) | .05 | — |

## Before any money

A broker check:
- the silver CFD spread at 09:30 NY;
- the swap rates;
- the minimum size (silver CFDs are often 1,000-5,000 oz per lot; micro-lots are needed for a small account).
