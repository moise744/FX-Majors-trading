# Historical Reconstruction — Diagnostic Dimension/Event-Type Decomposition: Results

**Pre-registered at `reports/HISTORICAL_RECONSTRUCTION_DIAGNOSTIC_DECOMPOSITION_PREREGISTRATION.md`.** Owner-directed (2026-09-20): decompose the already-frozen result rather than extend to EUR, per the explicit instruction that "the analysis should be diagnostic, not optimization" and that no new weighting/regime/target may be introduced based on what this decomposition finds. Every number below is a re-aggregation of z-scores already computed and saved to disk by the earlier reconstruction scripts — nothing is re-scored. Build script: `scripts/historical_reconstruction_diagnostic_decomposition.py`.

---

## 1. Dimension-level decomposition — the requested table

20-day horizon, DXY only, identical frozen decay/threshold. Format per cell: `strengthening/weakening`, where `+` = correctly signed, `-` = wrong signed, `!` = also individually significant (p<0.05).

| Dimension | 2019 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|
| **Growth** | −/− | −/− | +/+ | +/+ | +/+ |
| **Inflation** | +/+ | −/− | −/− | −/− | −/+ |
| **Labor** | −/− | +/+ | +/− | +/+ | **+!/+!** |
| Policy | missing | missing | missing | missing | missing |
| Risk | missing | missing | missing | missing | missing |
| Commodity | missing | missing | missing | missing | missing |

**This directly answers the owner's own question about what drives the 2023-2024 signal — and the answer is not what the pooled "combined" result alone suggested.**

- **Growth alone reproduces the clean 2019/2021-wrong vs. 2022-2024-correct split almost exactly** (5 of 5 years match the direction already seen in the combined score) — but NEVER reaches individual significance in any single year, at any point in this decomposition. Growth carries the *directional consistency*, not the *statistical weight*.
- **Inflation does NOT support the 2022-2024 pattern — if anything it cuts against it.** Inflation is the only dimension that gets 2019 CORRECTLY signed (the year the combined score gets most decisively wrong), while it is wrong-signed in 2021, 2022, and 2023, and only partially correct in 2024. Inflation is not a contributor to the 2023-2024 signal; on this evidence it is closer to a mild counterweight.
- **Labor carries the only individually-significant dimension-level result anywhere in this decomposition — both `strengthening` and `weakening` in 2024 clear p<0.05.** Labor is also directionally correct in 2021, 2023, and (partially) 2022, making it the dimension most consistently aligned with the overall pattern in absolute cell count, and the only one that reaches statistical weight on its own.

**A genuinely important, disclosed finding about 2019 specifically**: no single dimension cleanly "explains" 2019's own robust wrongness as an isolated cause. Growth and labor are BOTH wrong-signed in 2019; inflation is the one dimension that gets 2019 right. This means the combined score's own 2019 miss reflects growth and labor jointly outweighing a correctly-signed inflation contribution — not one bad dimension dragging down two good ones. The mechanism behind 2019's own robust counter-signal (confirmed, and strengthened, by the earlier robustness sweep) is not localized to a single dimension.

---

## 2. Event-type sub-family decomposition

Same format, one level deeper — within each of the three populated dimensions, split by pre-specified event-type sub-family (fixed before results were seen, per §1 of the pre-registration).

**Inflation** (cpi, ppi, pce, trade_prices, labor_cost): no sub-family shows a clean, consistent 2022-2024 pattern. CPI is the only sub-family reaching significance in 2024 on both labels; PPI reaches a partial significant hit in 2024; PCE is mostly wrong-signed throughout 2021-2024. **No single inflation sub-family drives the dimension's own already-weak, non-supporting role** — the dimension-level result in §1 is not concentrating in one hidden component within inflation.

**Labor** (payrolls, unemployment, claims, wages, other_labor): a genuinely broad-based pattern, not one dominant driver. Payrolls reaches significance in 2022 (a cell the AGGREGATE labor dimension itself did not reach individually). Unemployment and claims both reach significance in 2023 and/or 2024. Wages reaches significance in 2021 and 2024. **The labor dimension's own significant 2024 result reflects several sub-families independently pointing the same direction that year (unemployment, claims, wages all correctly signed in 2024), not a single flagship release carrying the whole dimension.**

**Growth** (retail, gdp, ism_pmi, housing, industrial_factory, sentiment): ism_pmi and industrial_factory show the most individually-significant hits (ism_pmi: 2022, 2023; industrial_factory: 2024), while retail is wrong-signed in most years including a significant wrong-signed cell in 2024 (`weakening` at −/+!, meaning the observed direction contradicts the predicted one with statistical confidence). **Growth's own clean directional consistency at the dimension level (§1) is not attributable to one sub-family either — it reflects a genuine mix, with retail specifically working against the pattern even as the dimension overall aligns with it.**

---

## 3. State level vs. state change — a clean, striking result

Testing whether the predictive content comes from the state's own current LEVEL (the already-reported, original construction) or from a recent CHANGE in that level (day-over-day first difference of the decayed score), on the combined growth+inflation+labor score.

**LEVEL** (already reported): 2019/2021 wrong, 2022/2023/2024 correct, 2023/2024 individually significant on both labels.

**CHANGE**: 2019 mixed (weakening correct), 2021 both correct (though not significant), 2022 mixed, **2023 BOTH WRONG-SIGNED**, **2024 BOTH WRONG-SIGNED**.

**This is close to a mirror-image reversal in exactly the years that mattered most.** The state's own current LEVEL carries the predictive content specifically in 2023-2024 (where CHANGE fails outright); CHANGE shows some directional alignment in the earlier, generally-wrong years (2019, 2021) where LEVEL itself failed. **Directly answering the owner's own question**: the signal in this construction comes from the accumulated LEVEL of the state, not from a recent shift in it — "USD inflation/growth/labor state is currently elevated" carries more information in this data than "USD state just became more hawkish."

---

## 4. Honest synthesis — what this decomposition establishes, and what it explicitly does not

**Established**: (a) growth carries the cleanest directional consistency with the already-known 2022-2024-vs-2019/2021 split, but no individual statistical weight; (b) labor carries the only individually-significant dimension-level results, concentrated in 2024, and reflects a genuinely broad base of sub-family agreement rather than one dominant release type; (c) inflation does not support the pattern and, if anything, mildly contradicts it, being the one dimension that gets 2019 right; (d) 2019's own robust counter-signal is not attributable to a single "bad" dimension — it reflects growth and labor jointly outvoting a correctly-signed inflation contribution; (e) the state's own LEVEL, not its recent CHANGE, carries the predictive content, and this distinction is itself sharpest in exactly 2023-2024.

**Explicitly NOT done, per the owner's own binding instruction**: no dimension or sub-family is reweighted, dropped, or recombined into a "better" score based on these findings. No new construction is proposed as a replacement for the already-frozen combined score. Every genuinely new candidate this decomposition surfaces — a growth-only standalone test, a labor-only standalone test (given it is the only dimension with real individual significance), an inflation-exclusion test, or a level-only (never change) construction as the deliberate standing design — is recorded here as a candidate for a FUTURE, separately and independently pre-registered test, never smuggled into this document's own reported result.

**Status of the standing classification**: unchanged. This document is diagnostic, not a re-test — `HRECON-USD-2023`'s own MARGINAL (general) / PROMISING-EXPLORATORY (2022-2024 sub-period) classification stands exactly as it was before this decomposition, now with a materially clearer understanding of which components are actually responsible for it.
