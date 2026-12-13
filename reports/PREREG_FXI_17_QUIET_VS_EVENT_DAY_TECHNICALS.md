# PRE-REGISTRATION FXI-17: intraday technical behaviours on quiet days vs event days (2015-2020 discovery) (2026-11-21)

Written before any price has been used with this day classification. Counts only: of 1,566 weekdays 2015-2020, 1,147 are event days and **419 are quiet days** (67-75 a year). The owner's idea, intraday form: the fundamental map (which days carry scheduled risk) as the condition for technical rules. New family. V1/V2 untouched. Decay gate (§18.2) applies.

## Day classification (ex ante, from schedules only)

- **Event day:** in 08:00-16:00 New York there is a high-importance US calendar item, an FOMC decision, or a scheduled speech by the Fed Chair, a Vice Chair or a Governor (the speech index lists scheduled times; content is not used, because it is unknown in advance).
- **Quiet day:** a weekday with none of these.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Statistical | Does price stretched from its intraday average revert more on quiet days? Does a break of the morning range continue more on event days? |
| Economic | On quiet days, moves are mostly liquidity and inventory noise that market-makers lean against (they revert). On event days, information arrives and moves carry (they continue) |
| Counterparty | Quiet days: impatient traders pushing price, against market-makers. Event days: late sellers or buyers caught by news |
| Execution | Entries at the next minute's ask/bid; exits at the opposite side; real Dukascopy spreads |
| Prediction a noise pattern would not make | Opposite signs by day type: reversion better on quiet days, breakouts better on event days |

## Instruments and data

EURUSD, USDJPY (Dukascopy) and XAU/USD (validated). New York session 08:00-16:00. `detector.prepare` validity. 2015-2020 only (asserted).

**Unit U:** the causal median of the previous 20 days' 08:00-16:00 mid range (log), per instrument.

## Behaviours (frozen)

- **B1 reversion:**
  - at 10:00, 11:00, 12:00, 13:00 and 14:00 New York, dev = log(mid / the mean mid since 08:00);
  - at the **first** decision point with |dev| ≥ 0.25 U, fade it: sell at the bid if dev > 0, buy at the ask if dev < 0, at the next minute;
  - exit 60 minutes later at the opposite side;
  - at most one trade a day.
- **B2 breakout:**
  - opening range = the high and low of the mid over 08:00-09:59;
  - the first minute close in 10:00-14:59 above the high (below the low) → buy at the ask (sell at the bid) at the next minute;
  - exit at 15:59 at the opposite side;
  - at most one trade a day.
- **P&L:** in bp of the entry price, net of the spreads paid.

## Tests (one-sided; Holm across all 12: 3 instruments × 2 behaviours × 2 tests)

- **B1-a:** mean net P&L on **quiet** days > 0.
- **B1-b:** quiet-day mean − event-day mean > 0 (Welch).
- **B2-a:** mean net P&L on **event** days > 0.
- **B2-b:** event-day mean − quiet-day mean > 0 (Welch).

**A behaviour passes for an instrument** if both a and b pass Holm p < .05, test a is positive in at least 4 of 6 years, and the decay gate holds (2019 + 2020 sum of test a ≥ 0).

**Power:**
- quiet days about 400 per instrument, so a quiet-day mean of +1 bp against an sd of about 25 bp gives power about 0.6;
- breakout trades on event days about 1,000.

## Interpretation (stated now)

- **B1 passes:** on quiet days stretched prices revert, so mean-reversion belongs to quiet days (a state-conditioned technical edge).
- **B2 passes:** breakouts belong to event days.
- **Only b passes (a contrast without a positive net):** the day type changes the behaviour, but not enough to pay costs. That is still useful (which tool to avoid on which day).
- **Nothing passes:** these technical behaviours don't depend on the scheduled-news state.

## No rescue

Day classification, decision times, thresholds, windows and costs are fixed.
