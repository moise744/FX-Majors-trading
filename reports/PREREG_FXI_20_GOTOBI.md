# PRE-REGISTRATION FXI-20: the Tokyo gotobi fix in USDJPY (2015-2020 discovery) (2026-11-21)

Written before any USDJPY price has been joined to the gotobi calendar. Calendar built in `engine/gotobi.py`: the 5th, 10th, 15th, 20th, 25th and the last day of each month, moved to the previous Tokyo business day for weekends or Japanese holidays (holiday list validated on 8 known cases). **431 gotobi days** 2015-2020. Flow mechanism with a documented, persistent counterparty (practitioner and academic literature on the "gotobi effect"; staleness flagged: it is well known). New family. V1/V2 untouched. Decay gate applies.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Statistical | Does USDJPY rise into the 09:55 JST Tokyo fix on gotobi days more than on other Tokyo business days, and fall back afterwards? |
| Economic | Japanese importers settle on gotobi days and buy USD at the 09:55 Tokyo fix (bank TTM rate). The demand is predictable, and banks pre-buy before the fix |
| Counterparty | Corporate importers trading at the fix regardless of price (a business need, not a view) |
| What makes them wrong | Nothing: they accept the fix price |
| Execution | Entry hours earlier is possible (07:00 JST = 22:00 UTC the previous evening); exit at 09:55 JST |
| Prediction a noise pattern would not make | The excess appears only on gotobi days (non-gotobi Tokyo business days ≈ 0) and is stronger on the month-end and 25th gotobi (traditionally the largest settlements) |

## Data and windows (frozen)

- USDJPY Dukascopy mid (`detector.prepare`), with FXCM as the second source; 2015-2020 only (asserted).
- Times in **Asia/Tokyo** (no daylight saving).
- **Pre-fix:** a = log mid(09:55) − log mid(07:00) on the same Tokyo date.
- **Post-fix:** b = log mid(11:00) − log mid(09:55).
- **Comparison days:** all other Tokyo business days (weekday, not a Japanese holiday) in the same years.

## Tests (one-sided; Holm across T1-T2)

- **T1:** mean a on gotobi days − mean a on other days > 0 (Welch), **and** mean a on gotobi days > 0.
- **T2:** mean b on gotobi days − mean b on other days < 0 (Welch): the post-fix reversal.

**Pass:** Holm p < .05, the predicted sign in at least 4 of 6 years (gotobi minus other), and the decay gate (the sum of 2019 + 2020 of the yearly gotobi-minus-other difference has the predicted sign).

**Reported:**
- the month-end/25th gotobi vs the other gotobi (dose);
- the trade: buy USDJPY at the 07:00 JST ask, sell at the 09:55 bid, net pips, by year;
- the same on other days (placebo).

**Power:** 431 gotobi days vs about 1,050 others. For an excess of 2 pips (about 2 bp) against an sd of about 15 bp, power is about 0.75.

## Interpretation (stated now)

- **T1 passes:** a flow-based, scheduled, retail-tradable effect. Next: FXCM, then V1, then engineering.
- **Fails:** the gotobi flow has been arbitraged away (the staleness gate) or is too small for retail costs.

## No rescue

Calendar rule, windows and tests are frozen.
