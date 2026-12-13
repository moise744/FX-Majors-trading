# PRE-REGISTRATION FXR-19: big Elliott 5-wave structures (4h, daily) with multiple-timeframe filters, independent era 2006-2014; plus a replication of the FXR-18 1-hour clue

Written 2026-11-30 after FXR-18 (row 6.189) and before touching 2006-2014 data for this family. Detector, entries, exits, costs and R exactly as FXR-18 (`scripts/fxr_18_elliott_5wave.py`, functions copied verbatim).

## Why
FXR-18's pre-stated ordering held (losses shrink with bigger structures: 5m −0.34, 15m −0.19, 1h 0.00 R; length 4 → 16 −0.25 → −0.12), and the 1h length-16 E1 cells were positive on all three instruments (+0.25 to +0.56 R, n ≈ 70 each, post hoc). The independent era tests both.

## Counterparty block (§37)
- Statistical: after a new 5-wave pattern on 4h or daily bars, does price reverse (mean R > 0)?
- Economic: large impulse waves end when late trend-followers are fully positioned; with the higher-timeframe trend, a 5-wave counter-move is a completed pullback (buyers return); against it, a 5-wave is the end of an exhausted trend.
- Prediction noise would not give: positive in more than one instrument, better with larger lengths, and above the random-direction control.
- Execution: next-bar open, structural or ATR stops, real spreads.

## Part R (replication of the FXR-18 clue; primary, one test)
1h bars, length 16, exit E1, gold + EURUSD + USDJPY pooled, 2006-2014. Pass: pooled mean R > 0, one-sided p < .05, and > 0 in at least 2 of 3 instruments.

## Part B (bigger structures × multiple timeframes; discovery)
- Bars: 4h (UTC-aligned) and daily (FX day ending 17:00 New York), from validated minute mid prices 2006-2014.
- Lengths 4, 8, 16; exits E1, E2 (as FXR-18; time stop 50 bars).
- Multiple-timeframe filter (higher timeframe: daily for 4h, weekly for daily; trend = sign of the last completed higher-timeframe close minus its 20-bar EMA):
  - **M0:** no filter;
  - **M1 with-trend:** trade only if the reversal side agrees with the higher-timeframe trend;
  - **M2 against-trend:** trade only if it opposes it.
- Grid 3 instruments × 2 timeframes × 3 lengths × 2 exits × 3 filters = 108 cells. A cell survives if: mean R > 0, BH q < .10 over 108, both directions > 0 when both have ≥ 10 trades, ≥ 20 trades, and (E2) above the random-direction 95th percentile (100 draws).
- Survivors and a Part R pass → one-shot check on 2015-2025 (4h/daily never computed there; 1h for 2015-20 already seen, so Part R's check uses 2021-2025 only). Pass: mean R > 0, one-sided p < .05, Holm across survivors.
