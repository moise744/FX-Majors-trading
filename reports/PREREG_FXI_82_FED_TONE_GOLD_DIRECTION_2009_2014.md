# PRE-REGISTRATION FXI-82: does a more hawkish Fed speech predict gold falling in the next hour? Independent era 2009-2014 (2026-11-22)

**Origin:** FXI-13 T2 (2015-2020): ρ(ΔS, gold next hour) −0.12, negative in 5/5 evaluable years, p .14 (EXPLORATORY). 2009-2014 has never been used for this. Written before any tone × gold value for 2009-2014 is computed.

## Rules (frozen)

- **Sample:** the FXI-81 speech table (`reports/phase4/FXI_81_speech_table.csv`): policy-relevant speeches (P ≥ 10) with measures and controls, timed 2009-2014, the clock/FOMC exclusion.
- **Tone change:** ΔS (the FXI-7 construction).
- **Outcome:** the gold log return t → t + 60 min (the `usd` column of that table, which holds the gold return because gold is not sign-flipped).

## Test

- **Primary:** Spearman ρ(ΔS, gold return) < 0, one-sided p < .05.
- **Also required:** negative in at least 4 of 6 years.

**Reported:**
- the Chair-only ρ;
- low-content speeches (placebo).

**Power:** about 66 policy speeches. For ρ −0.15 the power is about 0.4.

## No rescue

Frozen.
