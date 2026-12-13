# PRE-REGISTRATION FXI-63: is the Tokyo-morning USD/JPY bid stronger on the business day before a Japanese holiday break? (2015-2020 discovery) (2026-11-21)

Written before any pre-holiday statistic has been computed. The same mechanism as FXI-59/60 (importer USD demand at the 09:55 JST fix), with the opposite prediction: demand that cannot be settled on the holiday is pulled forward. New event family. V1/V2 untouched for it; the decay gate applies.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Mechanism | Japanese importers must buy USD for settlement; with Tokyo closed on the coming holiday(s), they buy at the last fix before the break |
| Counterparty | Non-profit commercial hedgers paying the fix price |
| Prediction a noise pattern would not make | The 07:00 → 09:55 JST USD/JPY move is larger on pre-break days than on ordinary days |

## Definitions (frozen)

- **PRE day:** a Tokyo business day whose next Tokyo business day is further away than normal because of at least one Japanese public holiday (Mon-Thu: the next business day > 1 calendar day ahead; Fri: > 3 days ahead). Holidays from `holidays.Japan`.
- **Groups:**
  - PRE (excluding gotobi days);
  - PRE∩GOTO (reported separately);
  - ORD = non-gotobi, non-PRE Tokyo business days.
- **Measure:** r = log(mid 09:55 / mid 07:00) JST, USD/JPY Dukascopy (FXCM second source), first valid minute within 20 minutes. 2015-2020.

## Test

- **T1:** mean r(PRE) > mean r(ORD), one-sided Welch.

**Pass:**
- p < .05;
- PRE > ORD in at least 4 of 6 years;
- the decay gate (2019 + 2020 > 0);
- FXCM with the same sign.

**Reported:**
- PRE∩GOTO;
- the trade: long USD/JPY 07:00 → 09:55 at the real ask/bid + $7 commission;
- per year.

**Power:** about 12-15 PRE days a year, about 80 in total. At +3 bp vs sd about 13, t ≈ 2.

## No rescue

The definition and window are frozen.
