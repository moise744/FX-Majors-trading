# PRE-REGISTRATION FXI-7b: replication of the Fed-speech volatility effect on the speeches FXI-7 excluded (2026-11-19)

Written after FXI-7 (RESEARCH_RULES.md 6.37) and **before any price measure has been computed for the speeches below**. What was looked at before writing: only counts (no outcomes) of how many speeches survive each exclusion rule (lesson M8).

## Why this is a new study, not a rescue

FXI-7 found +15.4% extra USD range in the hour after a policy-relevant Fed speech (n 50, Holm .009, policy-specific), but failed the year rule because its exclusion (any scheduled US item within [t − 2 h, t + 1 h]) left only 50 speeches. FXI-7b changes the exclusion to **high-importance items only**, for an independent reason: medium-importance releases (e.g. regional surveys, inventories) rarely move the dollar the way payrolls, CPI or the FOMC do.

**FXI-7b does not re-use FXI-7's evidence.** The primary sample is only the **52 new policy-relevant speeches**: those FXI-7 excluded and FXI-7b keeps. The 50 FXI-7 speeches are reported alongside but are not part of any test. The family is now FXI-7 + FXI-7b (two studies): a pass here needs Holm p < .05 within FXI-7b and also p < .025 for T1b (Bonferroni across the two exclusion versions).

## Counterparty block (§17)

As in FXI-7: Fed speeches re-price the expected rate path. Holders of positions built on earlier guidance, and option sellers pricing a quiet hour, are on the other side. The extra prediction a noise pattern would not make: the effect appears in speeches FXI-7 never saw, at the same size, and not in low-content speeches.

## Changes from FXI-7 (nothing else changes)

- **Exclusion:** a speech, and any control time, is excluded if a **high-importance** scheduled US item has a first_known within [t − 2 h, t + 1 h]. High importance means:
  - investing.com calendar rows with importance "high" (`data/econ_calendar/Economic_calendar_US.csv`, joined by calendar id to `us_calendar_actual`);
  - FOMC decisions.
- **Controls:** drawn as in FXI-7 (same weekday and minute, ±8 weeks, no Fed speech within ±2 h, market open), with the new exclusion; seed 20261120.
- **Year rule:** a year counts as evaluable if it has at least 4 new speeches with measures.

Text scoring, policy threshold (P ≥ 10), windows (60 min), measures (Y, V, USD return), ΔS and all code paths are those of FXI-7 unchanged (`engine/info/fedtone.py`, `scripts/fxi_7_fed_speeches.py` functions).

## Tests (new speeches only; Holm across T1b and T3b)

- **T1b (volatility):** OLS of (Y − Y_c) on (V − V_c) with a constant, robust standard errors; the constant > 0.
- **T3b (direction):** Spearman(ΔS, USD return over the hour) > 0. ΔS uses the previous 10 policy-relevant speeches of the full list, as in FXI-7.
- **F1b:** the T1 constant for low-content speeches (P < 10) under the new exclusion. If it is at least as large as T1b, the effect is labelled "not policy-specific".

**Pass:** Holm p < .05, and positive in at least 4 evaluable years (or all evaluable years if there are fewer than 4 evaluable years, but then the result is labelled UNDERPOWERED, not SUPPORTED); T1b additionally p < .025.

**Power (stated now):** about 42 new speeches are expected after market and control attrition. Using FXI-7's effect (+0.143 log) and residual sd (0.361), power is about 0.82 at the full effect and about 0.36 at half. T3b has low power (about 0.3-0.5 for ρ 0.2-0.3).

## Interpretation (stated now)

- **T1b passes:** Fed policy speeches raise USD volatility in the following hour; this is replicated on speeches FXI-7 never used. It would be a magnitude/state fact (like decisions), worth a V1 (2021-2023) one-shot check and use as a risk/timing input.
- **T1b fails:** the FXI-7 effect may be specific to its sample; it stays EXPLORATORY.
- **T3b:** a direction pass is unlikely at this n; a fail is "under-powered", not "absent".

## No rescue

No further exclusion variants. Any other change is a new study ID.
