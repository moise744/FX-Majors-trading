# PRE-REGISTRATION FXE-5: Japanese half-year and fiscal-year end (March, September) -> USDJPY (2026-11-09)

Written before any outcome is joined. Novel: only the gotobi fix (FXF-15) and generic month-end hedge rebalancing (MACRO-20) were tested; the Japanese book-closing months were not.

## Counterparty block (§23 rule 3)
| Question | Answer written before the test |
|---|---|
| Statistical | Does USDJPY fall over the last five New York business days of March and September (Japan's fiscal year-end and half-year end) more than over the last five days of other months? |
| Economic | Japanese companies close their books on March 31 (and report half-years on September 30). Exporters convert foreign earnings into yen, and institutions adjust hedges and repatriate to show yen balances on the closing date |
| Counterparty | **Japanese exporters and financial institutions**, who must sell dollars for yen before the closing date for accounting and regulatory reasons, not on a view of the exchange rate; their counterparty is whoever provides dollars at that time |
| What makes them wrong / vulnerable | They are not "wrong"; they are price-insensitive and their timing is known by the calendar |
| Execution | Short USDJPY in five daily segments, each from 17:15 New York the previous business day (18:00 New York Sunday for a Monday) to 16:50 New York on the day, so no weekend is held and no rollover is crossed; measured spreads, minimum 1.2-pip round trip per segment |
| Testable prediction a noise pattern would not make | The yen buying is specific to March and September, not other month-ends, and is stronger in March (the full fiscal year) than September |

## Definitions and tests
- Window: the five NY business days ending on the last NY business day of the month.
- Outcome per window: the sum of the five segment nets in pips (short USDJPY).
- **Events in discovery 2020-23: 8 (4 March, 4 September).** Placebo: the same window in the 40 other month-ends of 2020-23.
- **Pass (the only test, T1):** mean window net > 0; AND at least 6 of 8 windows positive; AND the mean exceeds the 95th percentile of 1,000 draws of 8 placebo month-ends; AND March mean > 0 and September mean > 0. Otherwise NULL/UNDERPOWERED.
- Descriptive: the continuous hold (including the weekend gap) and per-year values.
- **Power, disclosed:** with 8 events only a very large, consistent effect can pass. A fail does not prove absence.

## If it passes
Freeze; V2 2015-19 (10 events) one shot, then V1; second-source check.

## No rescue
No other window length, start day or month set is tried.
