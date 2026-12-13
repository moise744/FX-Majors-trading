# PRE-REGISTRATION FXI-78: independent-era check of the Fed-speech volatility effect (grade A) on USD/JPY 2006-2014 (2026-11-22)

**Record:** FXI-7/7b (2015-2020) and V1/V2 (2021-2025): USD movement +9-22% in the hour after policy-relevant Fed speeches (Governor/VC/Chair), both sources; grade A.

**This test:** 2006-2014 has never been used (USDJPY minute data validated 6.142; speeches backfilled with `scripts/backfill_fed_speeches.py 2006 2014`, the same index source and parser). Written before any 2006-2014 speech × price value is computed.

## Deviations from FXI-7 (forced by the data, disclosed now)

1. **Prices:** USD/JPY only (the other pairs are not owned before 2015). Y uses USD/JPY alone.
2. **Exclusions:** the item store has no scheduled US releases before 2015, so the exclusion becomes:
   - drop speeches with t in [08:00, 11:00) ET on weekdays (the 08:30 and 10:00 release clusters);
   - drop speeches on FOMC statement days (`data/events/fomc_meeting_dates.csv` from 2008; FOMC days 2006-07 are not excluded, disclosed).
3. Controls are drawn under the same exclusion rule.

## Rules otherwise frozen (FXI-7 definitions)

- Policy-relevant: P ≥ 10 (the same dictionary).
- **Y:** log(range of USD/JPY mid over (t, t + 60 min] / the causal median of the same at that NY 15-minute slot over the prior 60 usable FX days).
- **V:** the same for [t − 60, t).
- **Controls:** up to 6, the same weekday and minute, ±8 weeks, no Fed speech within ±2 h, seed 20261119.

## Tests

- **T1:** OLS of (Y − Y_c) on (V − V_c) with a constant, robust SE; the constant > 0, one-sided p < .05.
- **Falsification F1:** the same constant for low-content speeches (P < 10) is smaller.
- **Also required:** T1's constant positive in at least 5 of 9 years.

## Interpretation

- **Pass:** the grade-A volatility fact holds in a third independent era.
- **Fail:** era-specific, or USD/JPY-only and underpowered.

## No rescue

Frozen.

## Amendment (2026-11-22, after validating the speech index and BEFORE any price × speech value was computed)

- **Validation of `index_2006_2014.parquet`:** 515 speeches (Chair 183, Governor 255, Vice Chair 77), all texts present (median 23.4k characters).
- **The Fed archive gives no time of day for 2006-2008:** first_known is 00:00 NY for 100% / 100% / 90% of those years' speeches, vs 0-2% in 2009-2014 and 0.3% in 2015-2020.
- **Rule change, forced by the data:** speeches with a 00:00 NY time are **excluded** (their release time is unknown). The test therefore effectively covers **2009-2014**, and the year condition becomes "positive in at least 4 of 6 years".
- Nothing else changes.
