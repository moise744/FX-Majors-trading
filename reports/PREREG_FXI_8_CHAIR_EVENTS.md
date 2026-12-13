# PRE-REGISTRATION FXI-8: Fed Chair speeches and testimony, volatility and direction, 2015-2020 discovery (2026-11-20)

Written after counts only (no outcomes; lesson M8) and before testimony texts are downloaded. Motivated by Review 2: the Chair's events are the most informative Fed communication and were under-represented in FXI-7 (Chair n 8 at the outcome stage), and no direction test has been run on them as a group.

**Family:** FXI-8 is a new family (Chair events; direction is the main question). V1 and V2 can each be used once for it later, after a discovery result that deserves it. Disclosure: 5 V1 Chair speeches entered FXI-7-V1, so a later FXI-8 V1 test is labelled "partly seen".

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Statistical | Does the hour after a Chair speech or testimony show more USD movement than matched times, and does hawkish-minus-dovish tone change predict the USD direction? |
| Economic | The Chair's words are the strongest signal of the FOMC's reaction function between meetings |
| Counterparty | Positions built on the previous guidance; the consensus rate path |
| What makes them wrong | A shift in the Chair's tone relative to recent Fed communication |
| Execution | Not tested; direction within the hour would need the text read at release |
| Prediction a noise pattern would not make | Positive ρ(ΔS, USD return); larger volatility than for other officials (FXI-7 T2: +50% vs +7%) |

## Data and rules

Everything is as FXI-7 unless stated:
- **text scoring:** `fedtone.py`, policy P ≥ 10 for speeches;
- **measures:** Y and V over 60 minutes;
- **USD return:** mean over the 7 pairs, USD-positive sign;
- **controls:** up to 6 per event, same weekday and minute, ±8 weeks, no Fed speech or testimony within ±2 h, market open;
- **ΔS:** S minus the mean S of the previous 10 policy-relevant Fed texts by any official (speeches and testimony), causal.

Events:
- **Chair speeches 2015-2020**, policy-relevant (P ≥ 10);
- **plus Chair testimony 2015-2020** (the Fed testimony index; text = the testimony page; time = index time New York; every testimony counted as policy-relevant if P ≥ 10).

**Exclusion:** high-importance US calendar items + FOMC decisions within [t − 2 h, t + 1 h], **after removing from the list any entry that is the event itself** (any calendar item mentioning the Chair, testimony or the Monetary Policy Report: lesson D10). In 2015-2020 no such entry was flagged, so the list equals FXI-7b's.

**Expected n:** 24 speeches + up to 22 testimonies minus exclusions and market attrition, about 35-45.

## Tests (Holm across T1-T2)

- **T1 (volatility):** OLS of (Y − Y_c) on (V − V_c) with a constant, robust SE; constant > 0.
- **T2 (direction):** Spearman(ΔS, USD return over the hour) > 0.
- **F1:** the T1 constant on Chair low-content speeches (P < 10) should be smaller.

**Pass:** Holm p < .05 and positive in at least 4 evaluable years (≥ 4 events). If fewer than 4 years are evaluable: all evaluable years positive, labelled UNDERPOWERED.

**Power (stated now):**
- T1 with n 40 and the FXI-7 Chair effect (about +0.4 log, sd about 0.4): power > 0.95;
- T2: ρ 0.2 → about 0.42; ρ 0.3 → about 0.72.

A T2 failure is "under-powered", not "absent", unless ρ ≤ 0.

## Interpretation (stated now)

- **T2 passes:** Chair tone carries direction in the hour; worth one V1 test (2021-2023 Chair events) frozen as here.
- **T1 passes only:** Chair events are the strongest volatility events (risk management).
- **Both fail:** no evidence even for the Chair.

## No rescue

The lexicon, thresholds, windows, exclusion and tests are frozen. Press conferences are **not** included (they follow the decision by 30 minutes and are confounded with it); they would be a separate ID.
