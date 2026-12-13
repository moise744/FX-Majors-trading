# PRE-REGISTRATION FXE-9: laggard catch-up in the dollar factor (medium frequency) — 2026-11-12

Written before any FXE-9 number is computed. Owner direction: FX medium frequency. Targets EURUSD and USDJPY; the other five majors (GBPUSD, AUDUSD, NZDUSD, USDCHF, USDCAD) are signal inputs only. Dukascopy 1-minute bid + spread, discovery 2020-2023 only.

## Novelty
FX_H19 tested a daily EURUSD-vs-GBPUSD divergence; nothing tested minute-scale catch-up of one pair to the dollar move in the others. The signal excludes the target's own move from the factor (v23.1 construction-confound lesson).

## Counterparty block (§23 rule 3)
| Question | Answer |
|---|---|
| Statistical | When the other six majors show a large 5-minute dollar move and the target pair has barely moved, does the target follow over the next 15 minutes by more than costs? |
| Economic | A dollar shock (a US flow or headline) reaches all USD pairs, but quotes in a given pair can update with a short delay |
| Counterparty | **Liquidity providers whose quotes in that pair are stale** relative to the dollar move elsewhere; anyone who trades with them at the stale price gains |
| What makes them wrong / vulnerable | A stale quote while the common factor has moved; visible at the decision minute from the six other pairs |
| Execution | Decision at the close of minute t; market order at the measured bid/ask; exit 15 minutes later; costs = measured spreads with a minimum round trip of 1.0 pip (EURUSD) / 1.2 pips (USDJPY) |
| Prediction a noise pattern would not make | Catch-up appears when the pair **lagged** (own move ≤ 25% of the factor) and **not** when it already moved with the factor (own move ≥ the factor), and beats random minutes |

## Definitions (fixed now)
- USD-signed 1-minute log returns: for XXXUSD pairs −r, for USDXXX pairs +r (positive = dollar stronger). 5-minute sums.
- For target T: F = mean USD-signed 5-minute return of the six other pairs; U = T's own USD-signed 5-minute return.
- Threshold: for each day, q = the 99th percentile of |F| over that day's minutes; the threshold on day d = the median of q over the previous 20 trading days (causal).
- **Event:** |F| > threshold AND |U| ≤ 0.25 |F|. Trade T in the dollar direction sign(F) (EURUSD sold when the dollar rises; USDJPY bought). One open trade per pair; no trades 16:00-18:00 New York or on weekends.
- **Falsification:** the "already moved" events (|F| > threshold AND |U| ≥ |F|) traded the same way.
- **Placebo:** 1,000 draws of the same number of random minutes (same pair, same hours filter), with the same direction mix.

## Tests (discovery 2020-23)
Per pair and pooled: mean net pips per trade > 0 with one-sided p < .05 on day-level sums; positive in both halves (2020-21, 2022-23); above the placebo's 95th percentile; lagged > already-moved. Pass = pooled and each pair. Then: V1 2024-25 one shot, V2 2015-19 one shot, FXCM re-check.

## No rescue
No other threshold, lag ratio, holding time or pair is tried if this fails.
