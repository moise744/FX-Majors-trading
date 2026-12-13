# PRE-REGISTRATION FXI-24: hour-of-day drift scan (7 USD majors + gold), discovery 2015-2020 → V1 confirmation of survivors only (2026-11-21)

Written before any hour-of-day return has been computed in v6. A structured scan (RESEARCH_RULES.md §16: data-driven discovery is allowed only with multiplicity control and a held-out confirmation). New family. Decay gate applies.

## Counterparty block (§17)

Hour-of-day drifts arise from recurring flows: the Tokyo morning (importers), the European open (corporate hedging), the US open, London fixes and the New York close. Counterparties are scheduled business flows that trade regardless of price. A pure noise pattern would not survive held-out years or costs.

## Data and definitions (frozen)

- **Instruments:** EURUSD, USDJPY, GBPUSD, USDCHF, USDCAD, AUDUSD, NZDUSD (Dukascopy) and XAUUSD.
- **Cells:** 24 UTC hours × 8 instruments = 192.
- **Cell return:** log mid(HH:59) − log mid(HH:00) on weekdays (last valid within 4 minutes); `detector.prepare` validity (rollover and weekend minutes excluded, so hours touching 21-22 UTC are thinner).
- **Discovery 2015-2020:** for each cell, the mean (bp) and a t-test against 0 (two-sided).

**Selection (frozen):**
1. Benjamini-Hochberg q < .01 across the 192 cells;
2. the same sign in at least 5 of 6 years;
3. the decay gate (2019 + 2020 sum with the same sign);
4. **|mean| greater than the median one-hour round-trip spread cost** of that instrument at that hour (real bid/ask: entry at the ask, exit at the bid, or the reverse).

## Confirmation (V1 2021-2023, one shot, only for the selected cells)

- **Test:** the mean in the same direction, one-sided p < .05 after Holm across the selected cells, the net-of-spread trade mean > 0, and the same sign in at least 2 of 3 years.
- If **no cell is selected, V1 is not touched** and the scan is reported as NULL.

**Reported:** the full 192-cell discovery map (bp), the selected cells, and the V1 outcome.

**Power:** about 1,500 days per cell. A mean of 1 bp against an sd of about 12 bp per hour gives power about 0.98 per cell at α .05; BH at q .01 needs about 1.5-2 bp.

## No rescue

Cells, thresholds and the selection rule are frozen. No other aggregation (half-hours, sessions) without a new ID.
