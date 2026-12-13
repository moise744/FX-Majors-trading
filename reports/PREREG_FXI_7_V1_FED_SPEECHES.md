# PRE-REGISTRATION FXI-7-V1: one-shot V1 (2021-2023) test of the Fed-speech volatility effect (2026-11-19)

Written **before** any 2021-2023 speech text has been downloaded and before any 2021+ price has been computed on in this programme (RESEARCH_RULES.md v6 §18.1: V1 is one shot per family; "held out from this family, not untouched"). Looked at so far for 2021-2023: only speech counts per year from the Fed index (68, 46, 95), and the coverage of the calendar, FOMC dates and price files (counts only).

## What is tested

The FXI-7 / FXI-7b finding: in the hour after a policy-relevant speech by the Fed Chair, a Vice Chair or a Governor, USD movement is larger than at matched quiet times. The size was +15.4% (FXI-7, n 50) and +22.1% (FXI-7b, 47 new speeches). The effect is policy-specific (low-content speeches about +2%), and dictionary tone gave no direction.

## Counterparty block (§17)

As in FXI-7: speeches re-price the expected rate path. Holders of positions built on earlier guidance, and option sellers pricing a quiet hour, are on the other side. 2021-2023 is a harder test: the fastest hiking cycle in decades, when Fed speeches were watched closely, but also when volatility was high everywhere (the controls and the preceding-hour volatility adjust for that).

## Rules: exactly FXI-7b, frozen

Unchanged from FXI-7b:
- the text scoring (`engine/info/fedtone.py`) and P ≥ 10;
- the speaker titles;
- release time = index time in New York;
- Y and V over 60 minutes against the causal same-slot median of the previous 60 usable FX days (`burstvol.causal_slot_median`);
- the USD return construction;
- the exclusion of high-importance US calendar items and FOMC decisions within [t − 2 h, t + 1 h];
- controls: up to 6 per speech, same weekday and minute, ±8 weeks, no Fed speech within ±2 h, market open by the same rule.

Changes required by the period only:
- **Speeches:** dated 2021-01-01 to 2023-12-31, downloaded from the same official index into the raw store.
- **Prices:** loaded from 2020-09-01 so the 60-day causal expectations exist from January 2021. Outcomes are measured only for speeches and controls inside 2021-01-01 to 2023-12-31, and **no control and no outcome window may reach 2024** (V2 stays untouched).
- **Seed:** 20261121.
- **ΔS** uses the previous 10 policy-relevant speeches, including late-2020 ones (causal).

## Test (one shot)

- **Primary, T1-V1:** OLS of (Y − Y_c) on (V − V_c) with a constant, robust standard errors, over all policy-relevant 2021-2023 speeches. **Pass:** the constant > 0 with one-sided p < .05, **and** the constant positive in at least 2 of the 3 years (each year re-estimated, evaluable if ≥ 8 speeches).
- **Falsification F1-V1:** the same constant for low-content speeches (P < 10). If it is at least as large as T1-V1's, the result is labelled "not policy-specific" and does not count as a pass.
- **Secondary, reported only (not a gate):** Spearman(ΔS, USD return over the hour); the Chair-minus-others residual difference.

**Power (stated now):** the counts suggest about 60-70 policy-relevant speeches survive. With the discovery effect (+0.15 log, residual sd 0.36) and n 60, power is about 0.95. At half the effect it is about 0.5.

## Interpretation (stated now)

- **Pass:** the effect holds out of sample in a very different regime. Classification: **SUPPORTED (V1, held out from this family)** for a magnitude/state effect; V2 (2024-2025) and the forward record remain as further checks; no direction claim.
- **Fail:** the 2015-2020 effect does not carry into 2021-2023. FXI-7 stays as discovery evidence only, and V1 is spent for this family.

## No rescue

No change to any rule after the run. V1 cannot be reused for this family.
