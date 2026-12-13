# PREREG FXR-23: the "stacked probabilities" trend-pullback entry (MNQ, gold, EUR/USD, USD/JPY)

Written 2026-12-11, before any result of this construction was computed. Owner request: apply the educator video
(Jason, Tier One Trading, "if, then, and" framework) to MNQ, FX and gold, without the $15 risk constraint.
Source level 6 (educator), hypothesis generator only.

## The idea, as the video states it
No prediction; stack conditions that each "increase the probability", then repeat the same process hundreds
of times with a fixed reward-to-risk. The video's own example (long; shorts mirror it):
1. **F1 direction:** close above the 50-period EMA.
2. **F2 structure:** higher highs and higher lows.
3. **F3 location:** price pulls back into an area where buyers stepped in before (support).
4. **F4 momentum:** momentum slows on the pullback.
5. **F5 timing:** a bullish engulfing candle.

## Exact definitions (frozen)
- Bars: 15-minute and 1-hour. FX and gold: 24-hour bars built from Dukascopy 1-minute bid + half spread (the
  FXR-18/20 convention). MNQ: Databento RTH 1-minute (09:30-15:59 NY), resampled per day; indicators run on
  the continuous RTH series; no signal in the first 60 bars of a calendar year (per-year roll adjustment).
- ATR = 14-bar mean true range. EMA50 on closes. RSI(14), Wilder.
- Swings: pivot high at bar j if high[j] > the 3 bars before and the 3 bars after; known only at the close of
  bar j+3 (likewise pivot lows).
- F1: close[i] > EMA50[i].
- F2: the last two confirmed swing highs are rising AND the last two confirmed swing lows are rising.
- F3: low[i] within 0.5 ATR of either the older of those two swing highs (broken resistance) or the latest
  confirmed swing low.
- F4: RSI(14) < 50 at some bar in i-4..i.
- F5: bar i bullish, bar i-1 bearish, open[i] <= close[i-1] and close[i] >= open[i-1].
- Ladder: L0 = F5 only; L1 = F1+F5; L2 = F1+F2+F5; L3 = F1+F2+F3+F5; **L4 = all five (the video's setup)**.
  Secondary L5 = L4 + higher-timeframe agreement (close above EMA50 on 4-hour bars for 1-hour signals, on
  1-hour bars for 15-minute signals; last completed higher bar only).
- Entry at the next bar's open. Stop = lowest low of bars i-4..i minus 0.1 ATR, but at least 0.5 ATR from
  entry. Exits: X2 target 2R, X3 target 3R. Time limit: FX/gold 48 bars; MNQ the day's last bar (flat by 16:00,
  no overnight). Stop first if one bar touches both; a gap past the stop fills at the open.
- Costs: FX = entry-bar spread + 0.61 (EUR/USD) / 0.70 (USD/JPY) bp commission; gold = spread + $0.07/oz;
  MNQ = 1.5 pt round turn. Result in R (net / stop distance).
- One position per instrument and timeframe at a time (signals while in a trade are skipped).

## Periods
- Discovery: FX and gold 2015-2020; MNQ 2020-2022.
- One-shot check (only for what passes): FX and gold 2021-2023; MNQ 2023-2025.

## Hypotheses and pass rules
- **H1 (the video's core claim): stacking adds probability.** Pooled over instruments, timeframes and X2,
  mean R rises L0 → L4: L4 − L0 > 0 one-sided p < .05 (Welch), and the ladder's Spearman correlation with
  level > 0.
- **H2 (tradable): the full setup L4 makes money.** Primary cells: 4 instruments × 2 timeframes × 2 exits = 16.
  A cell survives if R > 0, BH q < .10 across the 16, both directions not negative (when each has ≥ 10 trades),
  the other exit of the same cell also > 0, and R above the 95th percentile of 100 random-direction draws on
  the same entries (X2). Pooled L4 (X2): R > 0 with one-sided p < .05 and positive on at least 3 of 4
  instruments.
- Survivors, or a passing pooled L4, get one check on the check period with the rules unchanged; pass there
  = R > 0 with one-sided p < .05 (Holm across checked cells).
- L5 (with the higher timeframe) is reported as secondary; it can only enter the check if L4 passes.
- No rescue: no other thresholds, pivot lengths, targets or filters after results.

## Counterparty block (§37)
- **Statistical:** does the five-condition setup earn more than its parts and more than random entries?
- **Economic:** a pullback in an established trend is where late trend-followers re-enter and short-term
  faders are trapped once the trend resumes.
- **Counterparty:** the faders who sold the pullback, and stop-losses of shorts placed above the engulfing
  bar; also liquidity providers who must reposition when the trend resumes.
- **What makes them wrong:** a trend that has inertia (autocorrelation over the next hours).
- **Decision-time evidence:** the engulfing close back through the prior bar's open while price sits on prior
  support.
- **Testable prediction a noise pattern would not make:** H1, each added condition raises R, and L4 beats
  random directions on the same entries.
- **Execution:** market entry at the next bar open, costs as above; 15-minute cells are the most cost-sensitive.
- **Prior evidence (staleness gate):** single candle patterns (v24.43) and level bounces (v24.42) were null on
  MNQ; multi-timeframe alignment helped slightly there. This is the stacked version, not yet tested.
