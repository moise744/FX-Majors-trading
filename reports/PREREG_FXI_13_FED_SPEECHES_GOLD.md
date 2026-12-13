# PRE-REGISTRATION FXI-13: Fed policy speeches and gold (XAU/USD), 2015-2020 discovery (2026-11-20)

Written before any gold price has been joined to a speech. Gold data was validated in RESEARCH_RULES.md 6.53: World Bank monthly cross-check with a median deviation of 0.074%; frozen periods are the daily break. The speech sample is the FXI-7b construction (115 policy-relevant speeches 2015-2020 surviving the high-importance exclusion; counts only, from FXI-9). New instrument, so a **new family**; V1 and V2 for gold are untouched.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Statistical | Is gold more active in the hour after a policy-relevant Fed speech than at matched times? Does a hawkish change in tone go with gold falling? |
| Economic | Gold pays no interest; its price falls when expected US real rates rise and when the dollar strengthens. Fed speeches move expected rates (FXI-7: USD +9-22% activity) |
| Counterparty | Gold positions held on the previous rate-path expectation |
| What makes them wrong | A hawkish (or dovish) shift that changes expected real rates |
| Execution | Not tested here; a direction pass would lead to a timed engineering study |
| Prediction a noise pattern would not make | Activity rises only after policy-relevant speeches (not low-content ones); ΔS and the gold return are **negatively** related |

## Data and rules (frozen; the FXI-7b machinery with gold as the price)

- **Speeches:** the Fed index 2015-2020 (Chair, Vice Chairs, Governors), the frozen `fedtone` dictionary.
  - Policy-relevant: P ≥ 10.
  - ΔS: tone change vs the previous 10 policy-relevant speeches (causal).
- **Exclusion:** high-importance US calendar items + FOMC decisions within [t − 2 h, t + 1 h] (as FXI-7b).
- **Gold:** Dukascopy XAU/USD 1-minute, mid = bid + spread/2 via `detector.prepare` (rollover, weekend, frozen and thin-day exclusions); 2015-2020 only (asserted).
- **Measures:**
  - Y = log(gold mid range over (t, t + 60] / the causal median of the same at that New York 15-minute slot over the previous 60 usable FX days);
  - V = the same over [t − 60, t);
  - g = gold log return over (t, t + 60];
  - a window needs at least 50 valid minutes.
- **Controls:** up to 6 per speech, same weekday and minute, ±8 weeks, no Fed speech within ±2 h, no excluded item, valid; seed 20261132.

## Tests (one-sided; Holm across T1-T2)

- **T1 (activity):** OLS of (Y − Y_c) on (V − V_c) with a constant, robust SE; constant > 0.
- **T2 (direction):** Spearman(ΔS, g) **< 0**.
- **F1:** the T1 constant on low-content speeches (P < 10) should be smaller; if not, "not policy-specific".
- **Reported:** Chair vs others; the gold reaction vs the USD index reaction (is gold just the inverse dollar?), as ρ(g, USD 1-hour return) at speeches.

**Pass:** Holm p < .05, the same sign in at least 4 of 6 years (years with ≥ 8 speeches; fewer evaluable years means all must agree, labelled UNDERPOWERED), and F1 not triggered.

**Power:**
- T1 at the FXI-7 USD size (+15%), n about 100: high (> 0.9);
- T2: ρ −0.2 gives about 0.8; ρ −0.15 about 0.6.

## Interpretation (stated now)

- **T1 passes:** Fed policy speeches are gold risk events too (Truth Sheet, risk rule).
- **T2 passes:** speech tone carries gold direction. Next: V1 (2021-2023), FXCM is not available for gold, so the cross-check is a second construction (gold vs USD-index consistency), then an engineering study.
- **Both fail:** gold does not react to Fed speeches beyond time of day and recent volatility.

## No rescue

Fixed: dictionary, thresholds, windows, exclusion, controls and tests.
