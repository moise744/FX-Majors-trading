# PRE-REGISTRATION FXI-5: does the other economy's own scheduled release fall inside big swings? (GBPUSD: UK CPI; USDCAD: Canadian LFS and CPI) (2026-11-18)

Written before these releases are joined to any movement or control.
- **Data:** item store `uk_ons_first_prints` (UK CPI, first_known 07:00 London; only `scheduled` quality used, conservative dates excluded) and `ca_statcan_first_prints` (unemployment rate and CPI, 08:30 Toronto).
- **Cases:** S2 swings and matched controls for GBPUSD and USDCAD, 2015-2020.

**Novelty:** FXI-1/2 measured US surprises only (consensus is owned only for the US). Here no consensus is needed: the question is only whether the **home release happens inside the window**, i.e. release timing.

## Counterparty block (§17)

Same mechanism as FXI-1/2 for the non-US currency: new information about that economy forces repricing of its rate expectations.

**Prediction a noise pattern would not make:** windows of big swings contain a home release more often than time-matched controls (the controls already match weekday and time of day, so a calendar artifact can only arise from day-of-month patterns, which ±8 weeks of matching largely balances).

## Test (Holm across the two pairs)

- **T1:** share of movements whose window [t0 − 1 h, t1] contains a home release, against the mean share of their matched controls. Paired, one-sided Wilcoxon, per pair.
- **Pass:** Holm p < .05 and the same sign in at least 4 of 6 years.
- **Reported:** the share of swings containing a home release (how many of the pair's big swings it could explain at most).

## Limits

- Release timing only (surprises cannot be measured without consensus);
- UK CPI only for GBP;
- controls exist mainly in calmer regimes.

## No rescue

The windows and series are frozen.
