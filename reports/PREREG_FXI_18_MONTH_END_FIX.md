# PRE-REGISTRATION FXI-18: month-end hedge rebalancing at the London 4 pm fix (2015-2020 discovery) (2026-11-21)

Written before any FX price has been joined to month-end equity returns. Data validated first: FRED NASDAQ100 (1986+), SP500 (from 2016-11 only, so not used), NIKKEI225 (1949+); 6/6 known closes exact. Flow-based mechanism (Review: what is left at retail speed is non-information flows). Literature clue (not confirmation): Melvin and Prins (2015), *Equity hedging and exchange rates at the London 4 p.m. fix*. New family. V1/V2 untouched. Decay gate applies.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Statistical | Does the month's US equity performance predict the USD's move into the 16:00 London fix on the last business day of the month? |
| Economic | Foreign investors hedge their USD equity holdings. When US equities rose during the month, their USD exposure grew, so their hedge rebalancing **sells USD** at the month-end fix (the benchmark they are measured against) |
| Counterparty | Passive hedgers who must trade at the fix regardless of price; dealers who pre-position |
| What makes them wrong | Nothing: they accept a cost to track the benchmark (a flow, not a forecast) |
| Execution | The signal is known the day before; entry at 15:00 London, exit at 16:00 at real spreads |
| Prediction a noise pattern would not make | USD falls into the fix after strong US equity months and rises after weak ones; nothing at a mid-month placebo; possibly a partial reversal after the fix |

## Data and definitions (frozen)

- **Fix day:** the last weekday of each month with a valid FX day (at least 1,000 valid minutes in the FX data), 2015-01 to 2020-12.
- **Signal S (US):** log(NASDAQ100 close on the last trading day before the fix day / its close on the previous month's last trading day): the month-to-date return known before the fix day.
- **Signal S_JP:** S minus the same month-to-date return of the NIKKEI225 (using its last close before the fix day).
- **Outcomes** (Europe/London time on the fix day):
  - u_in = USD index log change from 15:00 to 16:00;
  - u_post = from 16:00 to 17:00;
  - j_in = USDJPY log change from 15:00 to 16:00.
  - The USD index is the mean of the 7 USD-signed majors.

## Tests (one-sided; Holm across T1-T2)

- **T1:** Spearman(S, u_in) < 0.
- **T2:** Spearman(S_JP, j_in) < 0.

**Pass:**
- Holm p < .05;
- the predicted sign in at least 4 of 6 years (each year has 12 fix days);
- **decay gate:** the yearly ρ of 2019 + 2020 sum ≤ 0 (the predicted direction).

**Reported:**
- the after-fix reversal ρ(S, u_post);
- a mid-month placebo (the 15th, or the next weekday, 15:00-16:00 London);
- the trade: at 15:00 sell USD (buy EURUSD at the ask) if S > 0, buy USD if S < 0, exit 16:00 at the opposite side, net pips by year;
- the same trade on USDJPY with S_JP.

**Power:** 72 fix days. ρ −0.3 → about 0.8; ρ −0.2 → about 0.5.

## Interpretation (stated now)

- **Pass:** a predictable, flow-driven USD move into the month-end fix, a candidate edge with a clear counterparty. Next: V1 (2021-2023), the FXCM second source, then an engineering study.
- **Fail:** in 2015-2020 the fix flow is either too small, pre-positioned earlier in the day, or arbitraged away (the post-2015 fix reforms widened the fix window to 5 minutes).

## No rescue

Fix-day definition, signals, windows and tests are frozen. Other windows (e.g. the last 3 days) are new IDs.
