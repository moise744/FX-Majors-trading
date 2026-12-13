# Historical Reconstruction — Regime-Conditioned Test on Genuinely Fresh Years (2015-2018): Results

**Pre-registered in full at `reports/HISTORICAL_RECONSTRUCTION_REGIME_CONDITIONED_PREREGISTRATION.md`, including its own dated addendum disclosing a DXY-only scope reduction before this script was run or any result was seen.** Direct follow-up to `USD_2023_RECONSTRUCTION_RESULTS.md` §7's own year-by-year replication finding (2019/2021 sign-flipped, 2022-2024 correctly-signed, split along an apparent Fed low-rate-vs-hiking regime boundary) — this document is the pre-registered attempt to test that regime-dependence hypothesis on genuinely fresh years never used to notice the original pattern.

Build script: `scripts/historical_reconstruction_regime_conditioned_test.py`, reusing the exact frozen reconstruction functions from `historical_reconstruction_replication_by_year.py` (imported, not duplicated).

---

## 1. A second, genuine data-boundary limitation, disclosed honestly rather than worked around

The mechanical, pre-specified regime classification (trailing 12-month net change in the Fed funds rate as of each year's own January 1, using only genuinely-prior `Fed Interest Rate Decision` rows from the same historical calendar) **could only be computed for 2 of the 4 candidate years — 2017 and 2018.** The calendar's own data begins exactly 2015-01-01, with the first Fed decision row dated 2015-01-28 — there is no 2013 or 2014 data anywhere in this data source, so the "12 months prior" baseline the classification rule requires genuinely does not exist for 2015 or 2016. The build script correctly detected this and returned `insufficient_data` for both years rather than guessing or substituting an approximate figure. **Both computed classifications came out `hiking_regime`**: 2017 (rate 0.75% at year-start, up from 0.50% a year prior, +0.25pp net) and 2018 (rate 1.50%, up from 0.75%, +0.75pp net) — no `easing_or_hold_regime` comparison year was actually achievable within this fresh-year set, a genuine limitation on what this test can conclude, disclosed rather than glossed over.

**A disclosed discrepancy between the pre-registration's own narrative prediction and the mechanical rule's actual output**: the pre-registration predicted 2015 and 2016 would classify `easing_or_hold_regime` (based on general knowledge that the Fed sat near zero through most of this period) — the mechanical rule, applied exactly as specified, could not classify these years at all due to the data-boundary limitation just described, not because it disagreed with the prediction. This is reported as a limitation on test coverage, not a contradiction of the prediction itself.

---

## 2. Results

| Year | Regime | Label | Excess vs. naive baseline (20d, DXY) | p-value | Sign |
|---|---|---|---|---|---|
| 2017 | hiking_regime | strengthening | +0.000440 | 0.288 | Correct |
| 2017 | hiking_regime | weakening | −0.002096 | 0.063 | Correct (near-miss) |
| 2018 | hiking_regime | strengthening | +0.000159 | 0.533 | Correct |
| 2018 | hiking_regime | weakening | +0.001870 | 0.533 | **WRONG** |
| 2015 | insufficient_data (regime unresolved) | strengthening | +0.005529 | 0.392 | (n/a — no regime label) |
| 2015 | insufficient_data | weakening | −0.012501 | **0.010** | (n/a) |
| 2016 | insufficient_data | strengthening | −0.004068 | 0.522 | (n/a) |
| 2016 | insufficient_data | weakening | +0.012619 | **0.000** | (n/a) |

---

## 3. Honest interpretation — the regime-dependence hypothesis is NOT confirmed by this test

**Within the only genuinely regime-classified years (2017, 2018, both `hiking_regime`), the result is itself mixed, not a clean confirmation.** 2017 leans toward matching the already-observed "hiking regime → correctly signed" pattern (weakening's own sign is correct and reaches a near-miss, p=0.063) — but 2018, the OTHER hiking-regime year, shows the `weakening` label sign-flipped (wrong direction, though not close to significant). One supporting year and one contradicting year, both within the same mechanically-assigned regime, is not the clean replication the original hypothesis would need to be considered confirmed.

**2015 and 2016, though not mechanically regime-classified, are informative on their own terms and are disclosed rather than discarded**: 2015 shows correctly-signed results on both labels, with `weakening` independently clearing significance (p=0.010) — if 2015 is characterized informally as a low-rate/hold year (a reasonable real-world read, given the Fed sat at 0.25% for nearly the entire year before the December 2015 hike), this CONTRADICTS the original hypothesis's own prediction that low-rate years should be wrong-signed. 2016 shows wrong-signed results on both labels, with `weakening` independently clearing significance in the wrong direction (p=0.000) — if 2016 is informally characterized as a hold year (the Fed only hiked once, in December 2016, after a full year at 0.50%), this SUPPORTS the original hypothesis. These two years point in opposite directions from each other under the same informal characterization, adding further genuine ambiguity rather than resolving it.

**Overall, honest verdict**: this pre-registered, out-of-sample test does **not** confirm the regime-dependence hypothesis disclosed in `USD_2023_RECONSTRUCTION_RESULTS.md` §7. It also does not cleanly refute it — the sample achievable here (2 fully-classified years, both `hiking_regime`, showing one supporting and one contradicting result; 2 further years with informative but formally unclassifiable results pointing in opposite directions from each other) is simply too small and too mixed to draw a confident conclusion either way. **This is reported as a genuine, valuable negative-to-inconclusive result, exactly as informative as a clean confirmation would have been** — the original 2019-2024 regime split may have been more idiosyncratic to that specific 5-year sample than the "clean regime story" framing in §7 suggested, or the specific mechanical classification rule used here (trailing 12-month net rate change, a coarse two-way split) does not capture the real distinction well, or a larger sample of genuinely fresh years is needed before any regime-dependence claim can be trusted. None of these explanations is favored over the others by the evidence gathered here.

**What this means for the standing classification**: `USD_2023_RECONSTRUCTION_RESULTS.md`'s own MARGINAL (general, year-independent claim) / PROMISING-EXPLORATORY (2022-2024 sub-period specifically) split stands unchanged — this test neither strengthens nor weakens either of those two classifications, since it was testing a *third*, narrower regime-dependence claim that itself remains unresolved, not yet SUPPORTED and not yet REJECTED.

---

## 4. Explicitly disclosed scope limitations of this document

1. **DXY-only** (§0 of the pre-registration's own addendum) — the `combo_log_index` target measure (sign-adjusted EUR/USD+GBP/USD+USD/JPY) could not be tested for 2015-2018; the FX price-data download required to enable it proved intractable within this session (Dukascopy server-side rate-limiting, observed pace implying many hours for completion) and was left running in the background without being awaited.
2. **Only 2 of 4 candidate years mechanically regime-classified** (§1) — a hard data-boundary limitation (the calendar's own coverage begins exactly 2015-01-01, leaving no 12-months-prior baseline for 2015 or 2016), not a methodological choice.
3. **No further regime-classification refinement attempted in this same pass** — e.g., a three-way hike/cut/hold split, a different trailing window, or a different rate-change threshold — per RESEARCH_RULES.md §0.7's own standing discipline against retuning a methodology after seeing that the original version produced an inconclusive result. Any such refinement is a candidate for a fresh, independently pre-registered follow-up, not this document.
