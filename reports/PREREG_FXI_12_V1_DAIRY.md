# PRE-REGISTRATION FXI-12-V1: one-shot V1 (2021-2023) test of the dairy-auction → NZD effect (2026-11-20)

Written before any 2021+ price has been joined to a GDT event. Looked at so far for 2021-2023: only the event list. There are 72 Trading Events, 24 a year. The GDT data was validated on all events (`reports/ledgers/DATA_VALIDATION_GDT_2026-11-20.csv`).

## Why spend V1 now

The discovery result (FXI-12, RESEARCH_RULES.md 6.51) passed on both price sources but **decayed**: ρ by year was +0.64, +0.43, +0.10, −0.05, −0.35, +0.04 for 2015-2020. The owner's question is whether anything is left to trade. The V1 data will not grow, so waiting adds nothing. Power is about 0.59 at the discovery ρ (0.22) and about 0.35 at ρ 0.15. **A fail is the expected outcome if the decay is real, and is reported as such.**

## Rules: exactly FXI-12, frozen, except

- **Events:** 2021-01-01 to 2023-12-31.
- **Prices:** loaded from 2020-11-01 for the warm-up of nothing (no causal baseline is needed for T1; the T2 controls stay inside 2021-2023), to 2023-12-31; asserted nothing reaches 2024.
- **Seed:** 20261131.
- Same results time (12:00 UTC + duration), t₀ = results + 5 min, NZD index, window t₀ → t₀ + 60, AUD falsification, T2 activity with matched controls.

## Tests (one shot)

- **T1-V1:** Spearman(c, NZD-index return t₀ → t₀ + 60) > 0, one-sided p < .05, positive in at least 2 of 3 years, and ρ_AUD < ρ_NZD.
- **T2-V1:** the activity constant > 0, one-sided p < .05, positive in at least 2 of 3 years.
- Holm across T1-T2.
- **Reported:** the simple NZDUSD trade by year.

## Interpretation (stated now)

- **T1 passes:** the direction effect survived its decay. Next: an engineering study with realistic execution and the forward record.
- **T1 fails:** the dairy → NZD direction edge is gone (priced out). The Truth Sheet records "was real 2015-2017, dead since". T2 alone would remain a timing/risk fact.

## No rescue

No change after the run. V1 is spent for the FXI-12 family.
