# PRE-REGISTRATION FXI-23: "weekend gaps get filled" (7 USD majors, 2015-2020 discovery) (2026-11-21)

Written before any weekend-gap statistic has been computed. A common retail belief, not tested before in this repository (weekend gaps appear in RESEARCH_RULES.md only as a holding risk). New family. V1/V2 untouched. Decay gate applies.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Statistical | Does the Friday-close → Sunday-reopen gap reverse by Monday noon New York? |
| Economic | At the Sunday reopen liquidity is thin (Asia/Pacific dealers only), so the first prices overshoot weekend news; as liquidity returns the overshoot corrects |
| Counterparty | Thin early-Sunday quoting and stop orders triggered at the reopen |
| What makes them wrong | Overreaction in thin liquidity |
| Execution | Sunday spreads are wide; entry at the first valid minute ≥ 17:10 New York at the real ask/bid |
| Prediction a noise pattern would not make | The weekend reversal is clearly stronger than at the weekday 17:00 rollover (placebo) |

## Data and definitions (frozen)

- **Prices:** the 7 USD majors (Dukascopy mids + real bid/ask), with FXCM as the second source; `detector.prepare` validity; 2015-2020 only (asserted).
- **Weekend gap:** gap = log mid(first valid minute ≥ Sunday 17:10 NY) − log mid(last valid minute ≤ Friday 16:50 NY).
  - Notable gap: |gap| ≥ 0.15 × U, where U is the causal median of the previous 20 FX days' daily range.
- **Follow-through:** r = log mid(Monday 12:00 NY) − log mid(reopen).
- **Placebo:** on Tuesday-Thursday, gap_p = log mid(17:10 NY) − log mid(16:50 NY) and r_p = log mid(next day 12:00 NY) − log mid(17:10 NY), with the same notable threshold.

## Tests (one-sided; Holm across the 7 pairs)

- **Per pair:** Spearman(gap, r) < 0 over all weekends, **and** below the placebo Spearman(gap_p, r_p). The difference is tested by a week-block bootstrap (2,000 resamples).
- **Family claim:** at least 4 of 7 pairs pass (Holm p < .05, the predicted sign in at least 4 of 6 years, decay gate: 2019 + 2020 yearly ρ sum < 0).

**Reported:**
- the fill rate for notable gaps: the share whose price touches the Friday close by Monday 12:00 NY, vs the placebo;
- the **fade trade** on notable gaps: enter at the reopen against the gap (at the real ask/bid), target = the Friday close (filled when touched), otherwise exit at Monday 12:00 NY; net pips by pair and year.

**Power:** about 310 weekends per pair. ρ −0.15 → power about 0.85 per pair.

## Interpretation (stated now)

- **Family passes:** weekend gaps partly fill, a retail-tradable Sunday/Monday effect. Next: FXCM, then V1, then engineering at broker spreads (Sunday spreads are the binding cost).
- **Fails:** "gaps fill" is a myth for the FX majors in 2015-2020, or the fill is eaten by Sunday spreads.

## No rescue

Times, threshold, windows and tests are frozen.
