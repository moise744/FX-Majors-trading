# PRE-REGISTRATION FXI-90: the levels traders use, on EUR/USD, USD/JPY and gold: bounce or break, stop chosen by the data (mirror of MNQ v24.42; discovery 2015-2020) (2026-11-28)

**Owner:** "people use levels... why not us?"

**Earlier FX level work:**
- round numbers (FXI-39, NULL);
- the CAA1 volume-at-prior-extreme mechanism (v23.168: weakly real, about 10× below costs);
- the London-open break of the Asian range (FXI-85, NULL).

**New here:** plain first-touch bounce / break at 10 levels, with a data-chosen stop. MNQ v24.42 (same design) was NULL. Written before any FX/gold result.

V1/V2 untouched: only 2015-2020 is loaded. Decay gate applies.

## Counterparty block (§17)

Same as v24.42:
- **bounce:** breakout buyers absorbed by resting orders at the level;
- **break:** faders' stops beyond the level;
- the prediction a noise pattern would not make: it beats random-direction entries at the same minutes.

## Levels (10)

| Level | Definition |
|---|---|
| PDH / PDL / PDC | Prior FX-day (17:00 → 17:00 New York) mid high, low and close |
| AH / AL | Asian range, 00:00-06:59 London on the trading day |
| PP / R1 / S1 | Classic floor pivots from PDH / PDL / PDC |
| PWH / PWL | Prior Monday-Friday week mid high/low |

## Rules (frozen; FXI-89 grid and costs)

**Grid:** 1,440-minute FX-day mid grid.

**Classification:** levels above or below the 02:00 New York mid. Touches from 02:00 to 11:00 New York.

**Trades (first touch only):**
- **bounce:** a touch → fade at the next minute's open;
- **break:** the first close beyond → follow at the next minute's open.

**Risk and exit:**
- stop k × ADR20 (mean FX-day mid range of the prior 20 days), k ∈ {0.10, 0.15, 0.25};
- a chandelier trail of the same distance on 1-minute closes;
- exit at the latest 16:59 New York;
- cost = the real spread at entry + $7/lot.

**Cells:** 10 × 2 × 3 = 30 per instrument, 90 in all.

## Discovery 2015-2020

A cell survives if all hold:
- mean R > 0;
- BH q < .10/3 within its instrument;
- k-neighbour(s) > 0;
- above the 95th percentile of random-direction entries at the same minutes (200 seeds);
- the decay gate (2019 + 2020 > 0).

**Check:** V1 2021-2023, one shot, for survivors only.

## No rescue

All rules are frozen.
