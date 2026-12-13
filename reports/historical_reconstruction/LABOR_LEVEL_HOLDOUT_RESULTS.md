# Historical Reconstruction — Frozen Labor-Level USD Holdout Test: Results

**Pre-registered in full at `reports/HISTORICAL_RECONSTRUCTION_LABOR_LEVEL_HOLDOUT_PREREGISTRATION.md` before this script was run or any result was seen.** Tests the diagnostic decomposition's own sharpest finding — does the LABOR dimension's own LEVEL carry persistent USD-directional information — on 2015-2018, years never used to discover the labor/level finding. Build script: `scripts/historical_reconstruction_labor_level_holdout.py`.

---

## 1. A disclosed scope limitation, per the pre-registration's own §5 contingency

**DXY-only.** The combo target measure (sign-adjusted EUR/USD+GBP/USD+USD/JPY) requires GBP/USD and USD/JPY 2015-2018 data, which was still downloading in the background at the time this test was run (EUR/USD's own 2015-2018 files completed; GBP/USD and USD/JPY had not). Per the pre-registration's own explicit instruction, this is disclosed rather than waited on a second time — the combo cross-check is a genuine, planned follow-up once the download completes, not silently substituted or fabricated.

---

## 2. Result — labor_only vs. the original full_combined state, side by side, 20-day horizon, DXY

| Year | Construction | Label | Excess vs. baseline | p-value | Sign |
|---|---|---|---|---|---|
| 2015 | labor_only | strengthening | +0.004245 | 0.505 | Correct |
| 2015 | labor_only | weakening | −0.012216 | **0.018** | **Correct, significant** |
| 2015 | full_combined | strengthening | +0.005529 | 0.392 | Correct |
| 2015 | full_combined | weakening | −0.012501 | **0.010** | **Correct, significant** |
| 2016 | labor_only | strengthening | −0.003681 | 0.590 | Wrong |
| 2016 | labor_only | weakening | +0.006182 | **0.024** | **Wrong, significant** |
| 2016 | full_combined | strengthening | −0.004068 | 0.522 | Wrong |
| 2016 | full_combined | weakening | +0.012619 | **0.000** | **Wrong, significant** |
| 2017 | labor_only | strengthening | +0.000781 | 0.555 | Correct |
| 2017 | labor_only | weakening | +0.000489 | 0.766 | **Wrong** |
| 2017 | full_combined | strengthening | +0.000440 | 0.288 | Correct |
| 2017 | full_combined | weakening | −0.002096 | 0.063 | Correct (near-miss) |
| 2018 | labor_only | strengthening | +0.001406 | 0.263 | Correct |
| 2018 | labor_only | weakening | +0.000990 | 0.826 | Wrong |
| 2018 | full_combined | strengthening | +0.000159 | 0.533 | Correct |
| 2018 | full_combined | weakening | +0.001870 | 0.533 | Wrong |

---

## 3. Honest interpretation, directly answering the owner's own question

**"Does labor-level information continue to predict USD direction in genuinely unseen years, or was 2024 simply an unusually clean labor regime?"**

**The honest answer: this holdout test does NOT confirm the labor-level hypothesis as a stable, generalizable relationship.** Across the 4 holdout years, `labor_only` produces exactly one significant, correctly-signed cell (2015 weakening) and one significant, WRONG-signed cell (2016 weakening) — a genuine contradiction, not merely an absence of confirmation. 2017 and 2018 show no significant result in either direction. This is a materially different, and considerably less encouraging, shape than the 2023-2024 pattern that originally motivated this test (where BOTH labels were significant AND correctly signed in 2024 specifically, the cleanest result the labor dimension has produced anywhere in this program).

**Labor alone tracks the original full_combined construction closely, but does not add discriminating information on this holdout set.** In 3 of 4 years (2015, 2016, 2018) `labor_only` and `full_combined` show the identical sign pattern; in 2017 they genuinely diverge (`labor_only` weakening flips wrong-signed while `full_combined` weakening stays correctly signed, near-miss at p=0.063) — a real but modest divergence, not evidence that labor alone is meaningfully cleaner or noisier than the full combined state on these years.

**This result is more consistent with the owner's own second, more cautious framing than the first**: 2023-2024's own clean, doubly-significant labor result looks more like a genuinely unusual labor regime specific to those two years than a persistent, generalizable labor-state relationship. A single significant confirmation (2015) alongside a single significant contradiction (2016), with no signal at all in the other two years, is not the shape a robust, generalizable mechanism should produce on fresh data.

---

## 4. What this does and does not establish

**Does NOT establish**: that the labor dimension, in level form, is a validated or even a promising standalone USD-direction predictor. The holdout result is closer to a null-to-mixed outcome than a confirmation.

**Does establish**: a genuinely falsifiable, pre-registered test was run, and it did not confirm — exactly the valuable, honest negative result this program's own standing discipline treats as equally reportable to a positive one (RESEARCH_RULES.md §71/§0.5.5). The 2023-2024 labor-level finding from the diagnostic decomposition should now be understood as likely regime-specific rather than a general, always-on USD relationship, pending the still-outstanding combo-measure cross-check.

**Explicitly not done here, per the pre-registration's own §7**: no sub-family within labor was selected, re-weighted, or substituted after seeing this result. No new parameter was tried. This is reported exactly as it came out.

---

## 5. Outstanding, disclosed follow-up

Once the 2015-2018 GBP/USD and USD/JPY download completes, the identical frozen test should be re-run with the combo target measure included, and the result appended here as a dated addendum — not a new test, the same pre-registered methodology applied to the data that was originally intended but unavailable at the time this document was first written.
