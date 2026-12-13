# PRE-REGISTRATION FXENG-8: continuous position sized by the GLD-premium signal (silver and gold), engineering, descriptive (2026-11-22)

Written before any continuous-position result has been computed. Motivation: lesson R27. The regression is significant but the extreme-z trade is about break-even in 2015-2023, so this asks whether the information is monetisable when all signal days are used.

## Rule (frozen; nothing is selected)

- Daily position for day t (held from the 17:00 NY close of t to the close of t+1):
  - w_t = the mean over the last 5 archive days of clip(z / 2, −1, 1);
  - the archive day d is used from the FX day after d (PIT, as in FXENG-7).
- **Returns:** close-to-close daily log returns (Dukascopy mid).
- **Costs:**
  - \|w_t − w_(t−1)\| × (half spread + 0.5 bp commission);
  - plus financing on \|w\| (long: Fed funds + 2.5%; short: 2.5%) per calendar night.
- **Outcomes:** silver and gold.
- **Reported by period** (2006-14, 2015-20, 2021-23, 2024-25):
  - annual net % per unit of average gross exposure;
  - Sharpe;
  - max DD;
  - turnover;
  - and the same strategy with a random-sign z (100 seeds) as a control.

No pass/fail. This informs F9/F11 economics only.
