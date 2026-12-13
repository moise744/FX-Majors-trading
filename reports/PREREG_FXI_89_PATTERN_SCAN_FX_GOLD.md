# PRE-REGISTRATION FXI-89: the big pattern scan on EUR/USD, USD/JPY and gold (mirror of MNQ v24.43; discovery 2015-2020) (2026-11-28)

**Owner (2026-11-28):** "do all possible... patterns, multiple timeframes, W/V/U shapes, inside bars, support and resistance, mathematical models".

**Rules:** identical to `../MNQ-Futures-trading/reports/PREREG_PATTERN_SCAN_V24_43.md`. The same `patterns()` and `sim()` code is imported, not copied. Only the market details below differ. Written before any FX/gold result.

V1/V2 are untouched: **only 2015-2020 is loaded**. The decay gate applies to survivors.

## Counterparty block (§17)

Same as v24.43:
- continuation patterns are the faders' loss;
- reversal patterns are the late chasers' loss;
- the prediction a noise pattern would not make: the pattern beats same-day, same-direction random entries.

## Market details

| Item | Rule |
|---|---|
| Data | Dukascopy 1-minute bid + spread, `detector.prepare` validity |
| Day | The FX day (17:00 → 17:00 New York), on a 1,440-minute grid; gaps forward-filled; days with < 1,200 valid minutes dropped |
| Prices | Mid = bid + spread/2 |
| Entries | Only 02:00-11:00 New York (London open → New York midday) |
| Exit | At the latest 16:59 New York |
| Costs per trade | The real spread at entry + $7/lot commission (FX 0.61 / 0.70 bp; gold $0.07/oz) |
| Daily trend (ALIGNED) | Prior FX-day close vs its 20-day average |

**Cells:** 13 patterns × 3 timeframes × 2 × 2 = 156 per instrument, 468 in all.

## Discovery 2015-2020

A cell survives if all hold:
- mean net R > 0;
- BH q < .10/3 within its instrument (Bonferroni over 3 instruments);
- its m-twin > 0;
- above the same-day random-minute control's 95th percentile;
- the decay gate (2019 + 2020 > 0).

## Check

**V1 2021-2023, one shot,** for survivors only: mean R > 0, Holm p < .05.

## No rescue

All rules are frozen.
