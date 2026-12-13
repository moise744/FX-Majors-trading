# PRE-REGISTRATION FXR-8: US Retail Sales: can we call the side of the surprise the day before?

Written 2026-11-29, after FXR-7A (row 6.174, which showed Retail Sales moves USD by +8 to +11 bp in the surprise direction within 15 minutes, cost ~2 bp) and BEFORE any FXR-8 number. Calendar only (no prices) in this step.

## Why this release
Retail Sales is a market-moving release (row 6.174). In FXR-6 its anchoring call was 58.7% (headline), 61.7% (control group), not BH survivors.
**Economics stated in advance:** with hit rate h, the expected USD move in our direction is roughly (2h − 1) × the mean |reaction| (~14-16 bp), so h ≈ 0.60 gives ~3 bp against ~2.2 bp cost, which is thin. **A useful anticipation needs h ≥ ~0.65.**

## Counterparty block (§37)
- Statistical: does our call match the sign of (actual − consensus) for headline retail sales?
- Economic: retail sales contains car dealers (~20%) and petrol stations (~8%); car unit sales (BEA, out ~2 weeks earlier) and weekly petrol prices are public before the release; if the consensus is anchored or stale, they carry information.
- Counterparty: traders positioned on the consensus number at 08:30.
- Wrong side, visible beforehand: car sales and petrol moving strongly in one direction while the consensus stays near last month.
- Prediction noise would not give: a higher hit rate when the ingredients move strongly (top tercile of |model surprise|).
- Execution: not tested here (step 3, separate pre-registration).

## Inputs (all known by the day BEFORE the release, 00:00 NY; validated before use)
car sales % change (ALTSALES, ALFRED vintage of the day before; reference month vs prior month), petrol % change (GASREGW, reference-month mean vs prior month), consensus − previous print (anchoring), CB confidence change (latest two prints), Michigan sentiment change (latest two final/prelim prints), initial claims 4-week mean change vs the prior 4 weeks.

## Signals (fixed)
- **R1 walk-forward model of the surprise:** Lasso (standardised, alpha by time-ordered 5-fold CV) of (actual − consensus) on the inputs, refit before each release on all earlier releases (minimum 24), predicting the sign.
- **R2 anchoring:** sign(consensus − previous print) (FXR-6 S1, already seen at 58.7% in 2015-20: disclosed, reported as the reference).
- **R3 car-sales rule (no fitting):** sign(car-sales % change for the reference month − the mean of its prior 24 monthly % changes).

## Test
Discovery 2015-2020: hit rate over calls with actual ≠ consensus, one-sided binomial; primary R1, secondary R3 (Holm over R1, R3); R2 reference. Also hit rate by |R1 prediction| tercile. Pass for a one-shot 2021-2024 check: hit > 0.5, Holm p < .05. The economic bar (h ≥ 0.65) is reported, not gated, at this step. Also reported for the control group (Retail Control) descriptively.
