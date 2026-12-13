# PRE-REGISTRATION FXI-10: ECB Executive Board speeches and the euro, daily level, 2015-2020 discovery (2026-11-20)

Written after counts only: the ECB's public speech file (`all_ECB_speeches.csv`) has 674 speeches in 2015-2020; 354 are policy-relevant (P ≥ 10) on 306 distinct days. No price has been joined. Review 2, step 4: an independent test of "central-bank talk moves its own currency", for another bank. New family. V1 and V2 are available once each.

**Main limitation (binding):** the ECB file gives **dates, not times**. The test is therefore at the FX-day level. The direction test is a **same-day association** (part of the day's move may come before the speech), never a tradable timing claim.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Statistical | Is the euro more active on days with a policy-relevant ECB Board speech than on matched days? Does the change in tone go with the euro's direction that day? |
| Economic | Board speeches (Draghi, Lagarde, Lane, Schnabel and others) shape expectations for ECB policy between meetings, as Fed speeches do for the dollar (FXI-7, -8) |
| Counterparty | Euro positions built on the previous guidance |
| What makes them wrong | A shift in Board tone |
| Execution | Not testable at daily level with unknown times |
| Prediction a noise pattern would not make | The euro-specific activity rises (not the dollar's), only for policy-relevant speeches, more for the President |

## Data and definitions (frozen)

- **Speeches:** the ECB file (raw store, SRC-26), 2015-2020. The speech date is in European local time and is mapped to the FX day of that date (European daytime falls inside it).
  - Policy-relevant: P ≥ 10 with the frozen `fedtone` dictionary. Disclosed: the Fed-specific term "federal funds" will not match. The rest of the dictionary is generic.
  - Low-content: P < 10.
- **Euro index:** e = log EURUSD − (1/7) × Σ over the 7 other currencies' log USD value. In practice: log GBPUSD, log AUDUSD and log NZDUSD enter as given; log USDJPY, log USDCHF and log USDCAD enter negated; USD counts as 0. This is the euro's average log value against USD, JPY, GBP, CHF, CAD, AUD and NZD. It is built minute by minute, using only minutes where all 7 pairs are valid.
- **Day measures:**
  - Y = log(day range of e / the causal median of the previous 20 FX days' ranges of e);
  - Yp = the same for the previous FX day;
  - r = e's change over the FX day;
  - N_US = the number of high-importance US items + FOMC decisions that day (a control for dollar-driven days that leak into the crosses).
- **Exclusions:** ECB monetary-policy decision days (owned list), for events and controls.
  - **Disclosed:** euro-area data releases are not in the store (DATA-LIMITED). They are balanced only to the extent that controls share the weekday.
- **Controls:** up to 6 FX days with the same weekday within ±8 weeks; no ECB policy speech that day; not an ECB decision day; valid. Seed 20261126.
- **Tone change ΔS:** S minus the mean S of the previous 10 policy-relevant ECB speeches (causal).

## Tests (one-sided; Holm across T1-T2)

- **T1 (activity):** OLS of (Y − Y_c) on (Yp − Yp_c) and (N_US − N_US_c), with a constant, robust SE; constant > 0.
- **T2 (direction, same-day association):** Spearman(ΔS, r) > 0. If there are several policy speeches in a day, ΔS is the mean.
- **F1:** the T1 constant on low-content-only days should be smaller.
- **Reported, not gated:** President-days (Draghi, Lagarde) vs other Board members.

**Pass:** Holm p < .05, the same sign in at least 4 of 6 years, and F1 not triggered.

**Power:** n about 250-300 event days. For T2, ρ 0.15 has power about 0.8; ρ 0.1 about 0.5. For T1 the power is high for effects of about 5% or more.

## Interpretation (stated now)

- **T1 passes:** ECB Board talk raises euro activity on the day (a second bank, consistent with FXI-7).
- **T2 passes:** an association only. It needs speech **times** (not owned for history; the forward collector captures the ECB press feed) before any timing claim.
- **Both fail:** at the daily level, the ECB's speeches are not visible in the euro (they may be diluted by unknown releases, or priced within minutes).

## No rescue

The dictionary, thresholds, index, measures, exclusions, controls and tests are frozen.
