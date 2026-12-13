# PREREG FXF-17: home-hours weakness (time-of-day segmentation), two-era

**Written 2026-10-18, before any window return was computed** (owner: "keep hunting... especially in FX").

## Hypothesis and chain (§7)
Breedon & Ranaldo (2013, "Intraday patterns in FX returns and order flow") and Ranaldo (2009): a currency tends to **depreciate during its own home market's working hours** and recover during foreign hours.
- **Participants:** domestic firms and investors are net buyers of foreign currency (imports, foreign investment, hedging) during their own business hours.
- **Currency implication:** this creates predictable local-hours selling of the home currency.
- It is a structural flow (links 4-5), not an information signal.
- **Staleness gate:** it is a published pattern, so it is presumed priced until it survives net testing in both eras.

## Windows (New York time; DST handled by timezone library; weekdays only; never inside 16:55-17:10)

| Window | Hours (NY) | Home currencies | Predicted direction |
|---|---|---|---|
| **A** (Asia-Pacific hours) | 19:00 previous evening → 02:00 (Monday's window starts Sunday 19:00) | JPY, AUD, NZD weaken | USDJPY up, AUDUSD down, NZDUSD down |
| **E** (European morning, before New York) | 03:00 → 08:00 | EUR, GBP, CHF weaken | EURUSD down, GBPUSD down, USDCHF up |
| **U** (US-only afternoon, after London) | 12:00 → 16:30 | USD weakens | EURUSD, GBPUSD, AUDUSD, NZDUSD up; USDJPY, USDCHF down |

USDCAD is excluded: CAD and USD share home hours, so there is no prediction.

## Trade and costs
- Enter at the window-start bar's open: longs buy the ask (bid + spread), shorts sell the bid.
- Exit at the window-end bar's close, on the opposite side.
- The measured Dukascopy spread is crossed at both ends, plus 0.2 pip commission and slippage (as in FXF-16).
- **Stress** (reported): the §16 default round trips (EURUSD 1.0, USDJPY 1.2, GBPUSD 1.5, AUDUSD 1.3, USDCHF 1.6, NZDUSD 1.8 pips) instead of measured spreads.
- Window-start or window-end bar missing, or a flat window (holiday): skip.

## Data and periods
- Dukascopy 1-minute bid + spread.
- **Discovery: 2015-2023**, in 4 sub-periods: 2015-17 / 2018-19 / 2020-21 / 2022-23. The 2015-19 independent era and the 2020-23 discovery era are both inside this two-era design.
- 2024-25 (V1) and 2026 (V3) are not loaded.

## Tests (3, one per window; Holm across 3)
- **Unit:** the per-day mean signed net return (bp) across that window's pairs, in the predicted direction.
- **PASS for a window (all required):**
  1. pooled day-level mean net > 0, one-sided p < .05, Holm-adjusted < .05;
  2. mean net > 0 in all 4 sub-periods;
  3. above the 95th percentile of a sign placebo (each pair-day's sign randomised, 1,000 runs).

## Reported, not gated
- gross returns;
- per pair and per year;
- the cost stress.

## Falsification (stated now)
- **Wrong-home control:** apply window A's prediction to the European pairs, and window E's prediction to the Asia-Pacific pairs. Should be about 0. Reported.
- **If gross is about 0 in a window:** NULL.
- **If gross > 0 but net ≤ 0:** EXECUTION-LIMITED (cost-rejected), not an edge.

## If a window passes
Freeze it as FXC-2 and do a power check, then a one-shot on V1 2024-25.

**No rescue. No window, pair or hour changes after results.**
