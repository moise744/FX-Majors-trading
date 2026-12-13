# PRE-REGISTRATION FXI-79: does the Fed Chair's tone change predict the USD (vs JPY) direction in the next hour? Independent era 2009-2014 (2026-11-22)

**Origin:** FXI-8 T2 (2015-2020): ρ(ΔS, USD 60-min return) +0.30 for Chair policy speeches (n 24, p .077), EXPLORATORY / UNDERPOWERED; testimony ρ +0.60 (n 6); forward F4 is still to be written.

2009-2014 has never been used for Chair tone (the speeches were backfilled in 6.145; USDJPY minute data validated in 6.142). Written before any 2009-2014 tone × return value is computed.

## Rules (frozen; the FXI-7/8 constructions, USD/JPY only)

- **Speeches:** Chair (and Chairman) speeches 2009-2014 with a known time (not 00:00 NY), policy-relevant (P ≥ 10), passing the FXI-78 exclusion (weekdays 08:00-11:00 ET; FOMC days).
- **Tone:** S from `engine.info.fedtone.score`; ΔS = S − the mean S of the previous 10 policy-relevant speeches by any Fed official (causal, within the 2006-2014 index, timed or not, ordered by date).
- **Outcome:** the USD/JPY log return from t to t + 60 min (positive = USD stronger).

## Test

- **Primary:** Spearman ρ(ΔS, return) > 0, one-sided p < .05.

**Reported:**
- n;
- the sign hit rate;
- the same for Governor/Vice Chair policy speeches (a placebo: FXI-7 found no other-official direction effect).

**Power, disclosed:** about 30-40 Chair policy speeches. Power is about 0.5 for ρ 0.3. A fail is "not shown".

## Interpretation

- **Pass:** two eras with a positive Chair-tone direction effect → write F4 (forward) with priority.
- **Fail:** the 2015-2020 hint is not confirmed.

## No rescue

Frozen.
