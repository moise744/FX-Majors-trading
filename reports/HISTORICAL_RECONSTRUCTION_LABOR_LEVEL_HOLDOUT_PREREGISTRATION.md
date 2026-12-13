# Historical Reconstruction — Frozen Labor-Level USD Holdout Test: Pre-Registration

**Owner-directed (2026-09-20)**, given in full as a precise 5-point methodology after reviewing the diagnostic decomposition. Owner's own words, binding: *"Freeze everything learned so far... No new weights. No changing the decay because of 2023-24. No selecting releases because they look good. No redefining 'labor' after seeing results."* The decomposition sharpened the research question from "does an accumulated USD macro state contain directional information?" to the specific, falsifiable claim: **does the CURRENT LEVEL of the labor-market state contain persistent directional information about subsequent USD strength/weakness — tested on genuinely unseen years, not the years that produced this finding?**

---

## 1. What is frozen, carried over unchanged from the original construction

Every parameter of the already-reported reconstruction is carried over exactly as originally specified — nothing is retuned in light of the diagnostic decomposition's own findings: the labor-dimension event-type mapping (`nonfarm payroll`, `unemployment rate`, `average hourly earnings`, `adp`, `jolts`, `initial jobless claims`, `continuing jobless claims`, `challenger job cuts`, `labor force participation` — the identical substring list from `historical_reconstruction_usd_2023.py`), the causal expanding-window z-scoring per event type, the 10-trading-day decay half-life, the causal expanding-window neutral-band threshold (±0.25 SD), and the LEVEL classification rule (not the change rule tested diagnostically). No sub-family (payrolls, unemployment, claims, wages) is selected or excluded based on which one looked strongest in the decomposition — the full, original labor dimension is tested as a whole, exactly as it was originally defined before any 2023-2024 result was seen.

## 2. Holdout years, and an explicit disclosure of their own prior use

**2015, 2016, 2017, 2018** — the only years within `Economic_calendar_US.csv`'s own coverage never used to discover the labor/level finding (that finding rests entirely on 2019, 2021, 2022, 2023, 2024). **Disclosed explicitly, not hidden**: these same 4 years were already used once before, in the regime-conditioned test (`REGIME_CONDITIONED_FRESH_YEARS_RESULTS.md`) — but that test examined the FULL COMBINED state (growth+inflation+labor) against a Fed-hiking-regime classification, a structurally different question from the one asked here (does the LABOR DIMENSION ALONE, in LEVEL form, carry information). Reusing these years for this new, different hypothesis is not circular with respect to THIS test — the labor-level hypothesis was never touched, tuned, or even computed for these years before this document was written.

## 3. What is tested, side by side, exactly as the owner specified

For each of 2015-2018: (a) the LABOR dimension alone, LEVEL construction; (b) the original FULL combined state (growth+inflation+labor), LEVEL construction, run alongside as a direct comparison — "so we can see whether labor actually adds information or merely explains the earlier result," in the owner's own words. Both use the identical frozen parameters from §1.

## 4. Target measures and horizons — unchanged from the original reconstruction, not narrowed to the one that worked

Both DXY (fully available for all 4 years) and the sign-adjusted EUR/USD+GBP/USD+USD/JPY combination (contingent on the 2015-2018 price-data download completing — see §5) at the same three horizons already used throughout this work: 1, 5, and 20 trading days. The 20-day horizon is not singled out in advance merely because it was the horizon that showed significance in 2023-2024 — all three are reported for every cell, exactly as the original pilot did.

## 5. A disclosed data-availability contingency

The 2015-2018 EUR/USD+GBP/USD+USD/JPY download (launched for the earlier regime test, initially rate-limited) has continued in the background and EUR/USD's own 2015-2018 files are now fully compiled; GBP/USD and USD/JPY may still be completing. **If the combo target measure is not fully available by the time this test is run, DXY-only results are reported for the affected year(s), explicitly marked as such — never silently substituted or waited on indefinitely a second time.**

## 6. The specific question this test answers, stated as the owner framed it

*"Does labor-level information continue to predict USD direction in genuinely unseen years, or was 2024 simply an unusually clean labor regime?"* Both outcomes are pre-committed as valuable: a confirming result establishes labor-level as a specific, independently testable component of the macro-state framework, worth its own future development; a failing result establishes that the 2023-2024 concentration was likely regime-specific rather than a stable labor-state relationship — equally informative, reported with equal weight, per this program's own standing discipline (RESEARCH_RULES.md §71/§0.5.5).

## 7. Explicitly prohibited in this pass

No sub-family selection, no new weighting, no parameter retuning, no new regime definition, no dozens of alternative labor definitions tried until one works. Exactly the constraints the owner specified.

---

**Status**: pre-registered 2026-09-20, before `scripts/historical_reconstruction_labor_level_holdout.py` is run.
