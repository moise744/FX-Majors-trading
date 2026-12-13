# PRE-REGISTRATION FXI-25: gold's implied-volatility premium (GVZ − realised) and gold's next week (2015-2020 discovery) (2026-11-21)

Written before any gold return has been joined to GVZ. Data validated: Cboe GVZ = FRED GVZCLS on 4,318/4,318 overlapping days; known stress values plausible (2020-03-16 41.4). New information layer (option-implied). New family. V1/V2 untouched. Decay gate applies.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Statistical | Does a high volatility premium (implied above realised) predict higher gold returns over the next 5 trading days? Does a sharp jump in implied volatility predict the next week's direction? |
| Economic | Insurance sellers (option writers) demand a premium in fearful states; the variance-risk premium predicts returns in equities (Bollerslev, Tauchen and Zhou 2009). For gold, a high premium marks fear that later eases, and buyers of protection overpay |
| Counterparty | Hedgers paying up for gold protection |
| What makes them wrong | Overpaying for protection when fear is temporary |
| Execution | Daily signal at the 17:00 NY close, 5-day hold; a retail-feasible swing trade |
| Prediction a noise pattern would not make | A monotonic link across premium terciles; stronger at high premium |

## Data and definitions (frozen)

- **GVZ:** the daily close, Cboe; date d is known after the US close.
- **Gold:** the Dukascopy XAU/USD mid at the last valid minute of each FX day (17:00 NY); 2015-2020 for discovery (asserted).
- **Realised volatility:** RV20_d = the annualised standard deviation of the last 20 daily log returns (×√252 ×100).
- **Premium:** VRP_d = GVZ_d − RV20_d.
- **Jump:** J_d = the 5-day change in log GVZ.
- **Outcome:** R5_d = log gold(d + 5 FX days) − log gold(d).
- **Sampling:** every 5th FX day (non-overlapping) for the tests; all days, with HAC (5 lags), as the check.

## Tests

- **T1 (one-sided):** Spearman(VRP_d, R5_d) > 0.
- **T2 (two-sided):** Spearman(J_d, R5_d) ≠ 0.
- **Holm across T1-T2.**

**Pass:** Holm p < .05, the predicted sign in at least 4 of 6 years (T2: the observed sign), and the decay gate (2019 + 2020 sum with the same sign).

**Reported:**
- premium terciles (causal, from the past 252 days) vs the mean R5;
- the trade: long gold for 5 days when VRP is in its top tercile (real spread at entry and exit), net per trade and by year;
- **EVZ/EURUSD reproduction:** the same T1 for EURUSD's absolute 5-day move (a magnitude check only, since EVZ has no natural direction).

**Power:** about 300 non-overlapping weeks. ρ 0.15 → about 0.75 (one-sided).

## Interpretation (stated now)

- **T1 passes:** an option-implied state with direction for gold swings. Next: V1 (2021-2023), then an engineering study.
- **Fails:** gold's volatility premium carries no directional information at the weekly horizon.

## No rescue

Definitions and windows are frozen.
