# PRE-REGISTRATION FXI-11: do the other central banks' speeches move their own currencies? (2015-2020 discovery) (2026-11-20)

Written after counts only (no prices joined). New data: the BIS central bankers' speeches bulk files (`speeches-<year>.zip`, full texts, research use allowed), years 2015-2020 only, stored in the raw store as SRC-70. Policy-relevant speech days (P ≥ 10): BoE 102, BoJ 151, SNB 49, BoC 113, RBA 107, RBNZ 41. FXI-7 (Fed) and FXI-10 (ECB) found the effect for two banks; this tests whether it is general. New family. V1 and V2 are available once each.

## Counterparty block (§17)

As FXI-10, per bank: a central bank's own policy talk re-prices expectations for its own rates, so its own currency should become more active. Tone change should point the way.
- Who is wrong: positions built on the previous guidance.
- The prediction a noise pattern would not make: the **own** currency's index moves, not others'; only on policy-relevant speeches; more for the Governor.

## Data and definitions (frozen; FXI-10's method generalised)

- **Speeches:** BIS rows whose description names the bank:
  - "Bank of England", "Bank of Japan", "Swiss National Bank", "Bank of Canada", "Reserve Bank of Australia", "Reserve Bank of New Zealand";
  - date = the BIS date (the delivery date, as in the description);
  - policy-relevant: P ≥ 10 (frozen `fedtone` dictionary); low-content: P < 10.
- **Currency index for currency C:** v_C = the log value of C in USD (from the USD pair, sign-adjusted; USD = 0). index_C = v_C − (1/7) Σ over the other 7 currencies of v_X. It is built per minute from minutes where all 7 pairs are valid. For EUR this is exactly FXI-10's euro index (checked in code).
- **Day measures:** Y, Yp, r and N_US as in FXI-10.
  - Own-economy scheduled load N_home: UK first prints (ONS) for GBP, Canada (StatCan) for CAD, the MoF intervention days for JPY. These enter as a control where held. **JP, AU, NZ and CH releases are not held (DATA-LIMITED, disclosed).**
- **Exclusions:** the bank's own policy-decision days (owned lists: `cb_decisions*`, `cb_rate_changes_bis`) for events and controls.
- **Controls:** up to 6 FX days with the same weekday within ±8 weeks; no policy speech by that bank; not a decision day of that bank. Seed 20261128.
- **ΔS:** S minus the mean S of the bank's previous 10 policy-relevant speeches (causal). The mean ΔS is used on days with several speeches.

## Tests (per bank; one-sided; Holm across all 12 tests: 6 banks × T1, T2)

- **T1 (own-currency activity):** OLS of (Y − Y_c) on (Yp − Yp_c), (N_US − N_US_c) and, where held, (N_home − N_home_c), with a constant, robust SE; constant > 0.
- **T2 (direction, same-day association):** Spearman(ΔS, r) > 0.
- **F1 per bank:** the T1 constant on low-content-only days should be smaller.

**Bank pass:** Holm p < .05, the same sign in at least 4 of 6 years (years with ≥ 8 event days; fewer evaluable years means all of them must be positive, labelled UNDERPOWERED), and F1 not triggered.

**Family claim:** "central-bank policy talk raises own-currency activity" is supported if **at least 3 of the 6 banks pass T1**.

**Power:** T1 at the ECB size (about +6%, residual sd about 0.3) gives about 0.5-0.7 for 100-150 days, and below 0.4 for SNB and RBNZ. T2 at ρ 0.1 is low for every bank (0.2-0.4). Most T2 results will be under-powered; a T2 failure is not evidence of absence.

## Interpretation (stated now)

- **Family claim supported:** the "own bank's talk moves its currency" effect is general (Fed, ECB + ≥ 3 others). A risk/timing input for each currency.
- **Supported for some banks only:** report which. Smaller central banks may be priced by global (Fed) news more than by their own talk.
- **T2 passes for a bank:** a same-day association, needing timed data (forward).

## No rescue

Bank patterns, index, measures, exclusions, controls and tests are frozen.
