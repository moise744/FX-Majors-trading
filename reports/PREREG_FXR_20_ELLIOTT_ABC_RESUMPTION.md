# PRE-REGISTRATION FXR-20: Elliott trend resumption after a completed ABC correction (gold, EURUSD, USDJPY), all entry versions

Written 2026-11-30 after FXR-19 (row 6.190) and before touching any data for this family. Owner: test all possible angles, building on what we found, aiming at a validated indicator.

## What we carry forward
- 5-wave reversal is NULL (FXR-18/19); bigger structures lose less; daily patterns are too rare; reversal trades oppose the higher-timeframe trend, while **resumption trades follow it**, so the multiple-timeframe filter is meaningful here.
- Detection exactly as the LuxAlgo indicator (FXR-18 rebuild), causal, first detection only.

## Pattern (from the indicator's ABC rules)
After a new bullish 5-wave (points 1-6, wave 5 = point 6, size = |6 − 1|), the ZigZag forms A (low), B (high), C (low). The ABC is valid (indicator rule) when, at the pivot that sets C: the wave-5 point is the 4th-last ZigZag point, A and C stay above wave5 − 0.854 × size, and B stays below wave 5. Bearish mirror. A new 5-wave resets the state.

## Entries (all long after a bullish 5-wave + ABC; short in the mirror)
- **V1 at C:** next bar after the valid ABC is first detected.
- **V2 break of B:** first bar after V1 whose close is beyond B (before price passes C); entry next bar.
- **V3 new wave 1:** the indicator's own "possible new start of motive wave" (a pivot beyond wave 5 right after C); entry next bar.

## Exits
- **S1 structural:** stop 1 tick beyond C (plus spread), target 2R, time stop 50 bars.
- **S2 volatility:** stop 1.5 × ATR(14), target 2R, time stop 50 bars.
Stop first inside a bar that touches both. Costs as FXR-18. R = net / stop distance.

## Multiple-timeframe filter
- M0 none;
- M1 the trade direction agrees with the higher-timeframe trend (1h → 4h, 4h → daily; sign of the last completed higher-timeframe close minus its 20-bar EMA).

## Counterparty block (§37)
- Statistical: after a 5-wave + ABC, does price resume the original direction (mean R > 0)?
- Economic: corrections end when profit-takers and counter-trend traders are exhausted; trend-followers re-enter (buy the dip in a trend).
- Counterparty: counter-trend traders who faded the impulse and are stopped out when it resumes.
- Prediction noise would not give: M1 ≥ M0, V2 (confirmation) ≥ V1, profit on both sides, above the random-direction control.
- Execution: next-bar market entry, real spreads.

## Tests
- Discovery 2006-2014; 3 instruments × 2 timeframes (1h, 4h) × 3 lengths (4, 8, 16) × 3 entries × 2 exits × 2 filters = 216 cells.
- A cell survives if: ≥ 30 trades; mean R > 0; BH q < .10 over all cells; both sides > 0 when each has ≥ 10 trades; above the random-direction 95th percentile (100 draws, S2 cells; S1's stop is side-specific, so not applicable there); and a neighbouring length with the same entry/exit/filter also has mean R > 0.
- Survivors → one-shot check 2015-2025 (pass: mean R > 0, one-sided p < .05, Holm across survivors).
- Reported: per entry, per filter, per length, trades per year, win rate, average win/loss, $ at $15 risk.
- If something passes both: build a TradingView Pine Script indicator of exactly the frozen rule.
