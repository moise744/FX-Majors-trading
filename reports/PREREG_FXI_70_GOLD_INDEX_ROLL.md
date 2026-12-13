# PRE-REGISTRATION FXI-70: is spot gold weaker during commodity-index roll windows? (discovery 2006-2014; held-out 2015-2025) (2026-11-22)

Written before any roll-window statistic has been computed. A mechanical-flow (R26) test. Literature: Mou (2011), "Limits to arbitrage and commodity index investment: front-running the Goldman roll", shows price pressure on the expiring contract and the spread. Prior for **spot** is weak (arbitrage via EFP), stated now.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Mechanism | S&P GSCI / BCOM-tracking funds sell the front gold contract on business days 5-9 of the roll months (Jan, Mar, May, Jul, Nov for GC: Feb/Apr/Jun/Aug/Dec contracts) |
| Counterparty | Index funds, price-insensitive, on a published schedule |
| Prediction a noise pattern would not make | Spot gold is weaker over roll days 5-9 in roll months than over business days 5-9 in non-roll months |

## Rules (frozen)

- **Window:** the 17:00 NY close of business day 4 → the close of business day 9 of the month (US business days, `holidays.US`).
- **Price:** gold mid (Dukascopy, validated 2003-2025), the last valid mid of the FX day.
- **Groups:** ROLL months {1, 3, 5, 7, 11} vs other months.

## Test

- **Primary:** mean window return ROLL < OTHER, one-sided Welch, p < .05.
- **Also required:** ROLL < OTHER in at least 6 of 9 years (2006-2014).

**Held-out (only if a pass):** 2015-2025 one-shot, p < .10, at least 6 of 11 years.

**Reported:**
- the recovery window (days 10-14) as a mechanism check (pressure should reverse);
- the trade (short gold over the window in roll months, real spread + $0.07/oz + financing).

**Power:** 45 roll windows vs 63 others. With a window sd of about 2.3%, only about a 1% difference is detectable. A fail is "not shown".

## No rescue

The window and months are frozen.
