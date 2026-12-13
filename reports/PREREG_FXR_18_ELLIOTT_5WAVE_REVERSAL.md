# PRE-REGISTRATION FXR-18: LuxAlgo "Elliott Wave" 5-wave patterns: does price reverse after wave 5? (gold, EURUSD, USDJPY)

Written 2026-11-30, before any data is touched. Owner observation: on the LuxAlgo Elliott Wave indicator, after a 5-wave motive pattern the price reverses.

## Repainting warning (written before testing)
The indicator moves its (5) label to every new extreme while the pattern is "the same" (`gEW.l5.set_xy2`), and fades invalidated patterns to dotted lines. A chart viewed in hindsight therefore over-shows successful reversals. **The test trades each pattern only at the bar where it is first detected, using only information available then.**

## Rebuild (faithful to the Pine code)
- Pivots: `ta.pivothigh(high, len, 1)` / `ta.pivotlow(low, len, 1)`: bar i−1 is a pivot high if its high is above the `len` bars before it and the 1 bar after it (strict; Pine tie handling may differ slightly, disclosed). Confirmed at bar i.
- ZigZag: on a pivot high, if the last point was a low, append (direction +1); if the last point was a high and the new pivot is higher, replace it. Mirror for lows.
- Bullish 5-wave (evaluated on each pivot-high update, points _1.._6 = last six ZigZag points, _6 newest): W1 = _2−_1, W3 = _4−_3, W5 = _6−_5; valid if W3 is not the smallest of the three, _6 > _4, _3 > _1, _5 > _2. Bearish mirror on pivot lows.
- A pattern is **new** when its first four points differ from the current pattern's (the indicator's `isSame`). Only new patterns trigger.
- Lengths 4, 8, 16 (the indicator's three settings). Bars: 5-minute, 15-minute, 1-hour, built from validated minute mid prices (Dukascopy bid + half spread), continuous through the FX week.

## Trade (reversal hypothesis)
- After a new bullish pattern: SHORT at the next bar's open; after a new bearish pattern: LONG.
- **E1 indicator-style:** stop 1 tick beyond the wave-5 extreme (_6) plus the spread; target = the 0.5 retracement of the whole move (_1 → _6), the indicator's first Fibonacci level; time stop 50 bars.
- **E2 volatility-style:** stop 1.5 × ATR(14) beyond entry; target 2R; time stop 50 bars.
- Inside a bar touching both, the stop counts first. Costs: entry spread + commission (EURUSD 0.61 bp, USDJPY 0.70 bp), gold spread + $0.07. R = net / stop distance.
- Grid 3 instruments × 3 timeframes × 3 lengths × 2 exits = 54 cells.

## Counterparty block (§37)
- Statistical: is the mean R after a new 5-wave pattern positive?
- Economic: Elliott theory says impulse waves end in exhaustion; late trend-followers are the counterparty.
- Prediction noise would not give: profit on both bullish and bearish patterns, more at longer lengths (bigger structures), and above the random-direction control on the same entries.
- Execution: next-bar market entry, structural or ATR stops, real spreads.

## Tests
Discovery 2015-2020. A cell survives if mean R > 0, BH q < .10 over 54, above the random-direction 95th percentile (500 draws, same entries and exits), and both directions > 0. Survivors get one shot on 2021-2023 (pass: mean R > 0, one-sided p < .05, Holm across survivors). Also reported: the continuation (mirror) side descriptively, patterns per day, win rate, average win/loss, $ at $15 risk.

## AMENDMENT 1 (before any data result)
The random-direction control runs on E2 only (E1's stop and target are tied to the pattern's direction, so a random side is undefined) and uses 100 draws instead of 500 (runtime). For E1 cells the survivor rule uses the other conditions only.
