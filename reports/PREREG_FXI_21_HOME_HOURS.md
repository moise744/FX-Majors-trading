# PRE-REGISTRATION FXI-21: do currencies weaken during their own business hours? (2015-2020 discovery) (2026-11-21)

Written before any return has been computed with these session definitions. Literature clue (not confirmation): Breedon and Ranaldo (2013), "Intraday patterns in FX returns and order flow" (*Journal of Money, Credit and Banking*): currencies tend to depreciate during their local trading hours. **Staleness gate flagged** (published 2013). New family. V1/V2 untouched. Decay gate applies.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Statistical | Is a currency's own index return during its home business hours negative on average, and positive outside them? |
| Economic | During home hours local corporates and investors are the most active and, net, buy foreign currency (import payments, foreign investment, hedging), which sells the home currency. Outside home hours the pressure fades and the currency recovers |
| Counterparty | Local real-money and corporate flows that trade during working hours for business reasons, not views |
| What makes them wrong | Nothing: a liquidity/flow premium |
| Execution | Positions held for hours (retail-feasible); costs = the real spread of the USD pair used |
| Prediction a noise pattern would not make | Negative home-hours returns for most currencies at the **same local hours**, not one global time-of-day effect; the reversal outside home hours |

## Data and definitions (frozen)

- **Prices:** Dukascopy mids of the 7 USD majors, with FXCM as the second source; `detector.prepare` validity; 2015-2020 only (asserted).
- **Currency index** (`engine/movements/ccy_index.py`): EUR, JPY, GBP, CHF, CAD, AUD, NZD. **USD index** = the mean of the 7 USD-signed majors.
- **Home hours (local time, weekdays, ignoring local holidays):**

| Currency | Home hours |
|---|---|
| JPY | 09:00-15:00 Asia/Tokyo |
| AUD | 10:00-16:00 Australia/Sydney |
| NZD | 10:00-16:00 Pacific/Auckland |
| EUR | 09:00-17:00 Europe/Berlin |
| CHF | 09:00-17:00 Europe/Zurich |
| GBP | 08:00-16:00 Europe/London |
| CAD | 09:00-16:00 America/Toronto |
| USD | 09:00-16:00 America/New_York |

- **Daily measure:** h = the index log change from home open to home close (the last valid value within 4 minutes).
- **Outside measure:** o = the change from home close to the next weekday's home open.

## Tests (one-sided)

- **Per currency C (8 tests):** mean h < 0 (t-test; days are independent at this horizon; HAC with 5 lags as a check).
- **Holm across the 8.**
- **Family claim:** at least 5 of 8 currencies pass (Holm p < .05, negative in at least 4 of 6 years, decay gate: 2019 + 2020 ≤ 0).
- **Reported:**
  - the outside-hours return (the predicted reversal);
  - the tradable version per currency: sell the currency against USD at home open and buy back at home close, using the real bid/ask of its USD pair, in pips and bp, by year;
  - the FXCM reproduction.

**Power:** about 1,500 days per currency. A mean of −0.5 bp against an sd of about 30 bp gives power about 0.6; −1 bp about 0.98.

## Interpretation (stated now)

- **Family passes:** a persistent, flow-based daily effect. Next: FXCM, then V1, then an engineering study (net of real spreads).
- **Only some currencies pass:** report which; a single-currency pass needs its own V1.
- **Fails:** arbitraged away since publication (the staleness gate).

## No rescue

Session hours, measures and tests are frozen.
