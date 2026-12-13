# PRE-REGISTRATION FXI-46: does gold rise in Asian hours and fall in New York hours? (2015-2020 discovery) (2026-11-21)

Written before any gold session statistic has been computed. F2 (home hours) covered EUR/NZD, not gold. New family. V1/V2 untouched; the decay gate applies.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Economic | Asian physical demand (the Shanghai Gold Exchange and Indian buying) arrives in Asian hours. US futures, ETF and paper selling dominates New York hours |
| Counterparty | Physical buyers with non-speculative demand |
| Prediction a noise pattern would not make | The Asia-session return exceeds the New York-session return in most years, beyond gold's overall drift |

## Definitions (frozen)

- **Prices:** gold mid, Dukascopy 1-minute, validity; the level at a time = the last valid mid within the previous 15 minutes. 2015-2020 only.
- **Sessions per FX day:**
  - ASIA = 18:00 → 03:00 New York;
  - EUROPE = 03:00 → 08:20 New York;
  - NY = 08:20 → 17:00 New York (the COMEX day session to the close).
- Log returns per session.

## Tests (Holm across 2)

- **T1:** mean(ASIA − NY) > 0, one-sided Newey-West (5 lags) on the daily difference.
- **T2:** a long-ASIA-only trade (buy 18:00, sell 03:00 New York), net of the measured spread + $0.07/oz each day: mean > 0 and > a buy-and-hold comparison over the same days scaled to equal time in the market.
  - Implemented as: the session-trade net minus 9/23 × the daily buy-and-hold return > 0, Newey-West.

**Pass:**
- Holm p < .05;
- ASIA − NY > 0 in at least 4 of 6 years;
- the decay gate (2019 + 2020 > 0).

**Reported:**
- each session's mean bp/day and %/yr;
- per year;
- the NY short version (descriptive).

## No rescue

The session boundaries are frozen.
