# PRE-REGISTRATION FXR-10: trading US releases before AND after the news (gold, USDJPY, EURUSD)

Written 2026-11-29, after FXR-9 (row 6.177) and before any FXR-10 number. Owner: try before and after the release; include gold; structured entries, no random entries; stops always. Discovery prices 2015-2020 only; survivors get one shot on 2021-2023.

## Counterparty block (§37)
- **Before (part B):** forecasters anchor on the previous print (FXR-6: 54% pooled, held 2021-24). Counterparty: positions built on an anchored consensus. Prediction noise would not give: profit concentrated in the release segment (after 08:30) of trades opened before.
- **After (part A):** a release surprise is information; if it is absorbed slowly (dealers' and funds' re-hedging, Asian/European reallocation later in the day), the move continues after the first minutes. Counterparty: late faders and traders who already took profit. Prediction noise would not give: continuation larger for larger surprises (top half of |z|), and the same sign in all three instruments.
- Execution: market orders at bid/ask (gold spread + $0.07, FX spread + 0.70 bp), minute bars, stops with worst fill in the bar that crosses them.

## Events
NFP, CPI m/m, Retail Sales m/m, 2015-2020, at 08:30 NY (BLS/Census schedule). Consensus/actual from the validated calendar. Surprise z = (actual − consensus) / sd of the prior 24 surprises of the same series. "Stronger US" direction: USDJPY long, EURUSD short, XAUUSD short.

## Part B, before the release (anticipation = anchoring S1 = sign(consensus − previous print), oriented so that a higher number = stronger US)
Entries (all before 08:30):
- B1 previous day 16:00 NY close;
- B2 08:00 NY;
- B3 08:25 NY;
- B4 quiet-range breakout: on 15-minute bars from 16:00 the previous day to 08:15, a consolidation = last 8 bars' range ≤ 0.6 × the median 8-bar range over the prior 20 days (causal); enter at the next minute open after the first 15-minute close beyond the range in our direction, stop just beyond the opposite side; no setup → no trade;
- B5 higher-timeframe agreement: enter at 08:00 only if the last completed 4-hour close is on our side of its 20-bar EMA.

Exits 08:45 and 09:30 NY. Stop (B1, B2, B3, B5) = median |move| over the same window across the prior 12 releases of the same series. Grid 3 releases × 3 instruments × 5 entries × 2 exits = **90 cells**.

## Part A, after the release (direction = sign of the surprise, known at 08:30; trade only if |z| ≥ 0.5)
Entries at the open of 08:31, 08:35, 08:45, 09:00 NY; exits 10:00, 12:00, 16:00 NY. Stop = median |move| over the same window across the prior 12 releases. Grid 3 × 3 × 4 × 3 = **108 cells**.

## Pass (each part separately)
A cell survives if: mean R > 0; BH q < .10 within its part; above the random-direction 95th percentile (1,000 draws); above always-long-"stronger US"; and both neighbouring entries (same release, instrument, exit) have mean R > 0 (B4/B5 neighbours = B2/B3). Survivors → one-shot check on 2021-2023 prices (pass: mean R > 0, one-sided p < .05, Holm across survivors).
Reported: win rate, average win/loss, $ at $15 risk per trade, by year, before/after-release segments (part B), and continuation by |z| half (part A).
