# PRE-REGISTRATION FXI-26: day-of-week scan (7 USD majors + gold), discovery 2015-2020 → V1 for survivors only (2026-11-21)

Written before any day-of-week return has been computed in v6. Same structure as FXI-24 (§16 structured scan).
- **Cells:** 8 instruments × 5 weekdays = 40.
- **Daily return:** FX day close to close (the last valid mid of each FX day, 17:00 New York), labelled by the FX day's weekday.
- **Selection (frozen):**
  1. BH q < .05 across the 40 cells;
  2. the same sign in at least 5 of 6 years;
  3. the decay gate (2019 + 2020 sum with the same sign);
  4. |mean| > the median round-trip spread at 17:00 New York (entry at ask/bid at the previous FX day's close, exit at the opposite side).
- **V1 (2021-2023, one shot, selected cells only):** the mean in the same direction, one-sided, Holm across selected cells; the net trade > 0; the same sign in at least 2 of 3 years.
- **If no cell is selected, V1 is not touched.**
- **Counterparty:** weekly business cycles (corporate payment days, fund flows at week start or end, Asian Monday opens). Noise would not survive V1 and costs.
- **Power:** about 300 days per cell. A mean of 5 bp against an sd of about 50 bp gives power about 0.7.
- **No rescue.**
