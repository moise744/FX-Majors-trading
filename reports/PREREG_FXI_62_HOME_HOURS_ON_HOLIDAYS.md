# PRE-REGISTRATION FXI-62: is the EUR / NZD home-hours weakness (F2) absent on their home holidays? Mechanism test, 2015-2020 (2026-11-21)

Written before any holiday split of home-hours returns has been computed. A mechanism test for forward test F2 (FXI-21: EUR index 09:00-17:00 Berlin −1.61 bp/day, NZD 10:00-16:00 Auckland −1.71 bp/day), modelled on FXI-59 (gotobi: the bid vanishes on Japanese holidays). F2's frozen rule is not changed by this.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Mechanism | Home-country importers and real-money investors sell their currency for USD during home business hours (non-profit commercial flow) |
| Prediction | On home public holidays (home banks closed) the home-hours weakness disappears: home-hours return on holidays > on ordinary days |
| Counter-reading | If holidays show the same weakness, the effect is a clock or liquidity artefact, not home commercial flow |

## Definitions (frozen; the FXI-21 construction)

- **Index:** the currency index (`ccy_index`, 7 USD pairs, Dukascopy 1-minute mids, validity).
- **Home windows:** EUR 09:00 → 17:00 Europe/Berlin; NZD 10:00 → 16:00 Pacific/Auckland.
- **Weekdays only.** The level = the last valid index value within 5 minutes.
- **Holidays (weekdays):**
  - EUR: TARGET closing days (`holidays.financial_holidays("ECB")`);
  - NZD: New Zealand national holidays (`holidays.NZ`).
- **ORD:** all other weekdays.

## Tests (one-sided Welch: holiday > ordinary; Holm across 2)

- **T1:** EUR.
- **T2:** NZD.

**Mechanism supported if:** Holm p < .05 for at least one currency, its holiday mean ≥ 0, and FXCM agrees in sign.

**Reported:**
- counts;
- per-year means;
- descriptive: the same split for JPY / AUD / CHF / GBP / CAD.

**Power, disclosed:** EUR has few TARGET weekday holidays (about 4 a year, about 24); NZD about 10 a year (about 55). The EUR test is weak.

## No rescue

Windows and calendars are frozen.
