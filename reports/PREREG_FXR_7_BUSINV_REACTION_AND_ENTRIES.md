# PRE-REGISTRATION FXR-7: does USD react to the Business Inventories surprise? If yes, structured early entries

Written 2026-11-29, after FXR-6 (row 6.173), before any FXR-7 price is computed. Discovery prices 2015-2020 only. Owner: no random entries, a reasoned entry strategy, dynamic, multi-timeframe if useful; never enter after the release.

## Facts found before writing (calendar)
Business Inventories (BI) is released at 10:00 NY on 120/120 occasions, always on a US Retail Sales day (08:30), and with the Michigan survey at 10:00 on 27 days (confound → excluded from part A).

## Counterparty block (§37)
- Statistical: does USD move in a consistent direction with the BI surprise in the minutes after 10:00?
- Economic: BI is mostly known from earlier component releases, so the consensus is stale (FXR-6) and the surprise is probably small news for FX.
- Counterparty: traders who react to the headline surprise at 10:00.
- Wrong side, visible beforehand: the anchoring gap (FXR-6 S1).
- Prediction noise would not give: a reaction sign that is the same in both pairs and in both halves (2015-17, 2018-20).
- Execution: market orders at bid/ask, minute bars, worst-fill stops.

## Part A, the gate (2015-2020)
Surprise z = (actual − consensus) / sd of the prior 24 BI surprises (causal). Move m = USD direction (USDJPY +, EURUSD −) of the close 09:59 → 10:15 NY, in bp. Michigan days excluded.
Pass: Spearman(z, m) with two-sided p < .05 in at least one pair, the same sign in both pairs, AND the mean |m| on surprise days ≥ 2× the round-trip cost (spread + 0.70 bp). Also reported: 09:59 → 10:05 and 10:30, the halves, and the same for the 08:30 retail-sales minute (to show the scale).
If A fails, part B is not run (no trading value) and BI-ANCHOR stays a forecasting finding only.

## Part B, structured entries (only if A passes; discovery 2015-2020)
Direction = S1 call (sign(consensus − previous BI print)) × the reaction sign estimated in part A. Window = from 16:00 NY the previous day to 09:55 NY on the release day. Exit 10:30 NY or stop. Costs as above.
- **B1 day before:** enter at the previous day's 16:00 close; stop = median |move| over the same window across the prior 12 BI releases.
- **B2 morning:** enter at 08:00 NY; stop as B1.
- **B3 just before:** enter at 09:55; stop as B1.
- **B4 quiet-range breakout (consolidation):** on 15-minute bars inside the window, a consolidation = the last 8 bars' range ≤ 0.6 × the median 8-bar range of the prior 20 sessions (causal). Enter at the next open after the first 15-minute close beyond that range in our direction; stop just beyond the opposite side of the range. No setup by 09:55 → no trade.
- **B5 higher-timeframe agreement:** enter at 08:00 only if the 4-hour trend (last 4-hour close vs its 20-bar EMA) agrees with our direction; otherwise no trade; stop as B1.
- Grid 5 × 2 pairs = 10 cells. Survivor: mean R > 0, BH q < .10, above the random-direction 95th (1,000), above always-long-USD. Survivors → one-shot check on 2021-2023 prices.
