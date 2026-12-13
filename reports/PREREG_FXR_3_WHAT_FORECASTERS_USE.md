# PRE-REGISTRATION FXR-3: what do the forecasters use? (step 1 of the release-surprise program)

Written 2026-11-29, before any model is fitted. Owner direction: first find, per currency and release, the inputs the professional forecasters use, by a checkable method (statistics / machine learning, not guesses), so we can watch those inputs day by day.

## Scope and data limit
Only USD has a consensus history (investing.com calendar 2015-2024, validated in row 6.167 / DATA_QUALITY_REPORT). Other currencies (GBP, CAD, NZD...) have first prints but no consensus → **DATA-LIMITED** until a free consensus source is found and validated. Releases here: **NFP (headline change)**, **CPI m/m**, **core CPI m/m**.

## The idea
Target A = the consensus (what forecasters predicted). A model of A on inputs known before the release shows **which inputs the forecasters follow**.
Target B = the actual first print. The same model of B shows which inputs predict the real number.
An input that matters for B but less for A is a candidate the forecasters **under-use** → it goes to step 2 (the surprise and the entry test), which is a separate pre-registration. FXR-3 itself makes no trading claim.

## Inputs (declared now; value = latest print with first-known ≤ release − 5 min; nothing later)
- **NFP:** previous NFP first print; mean of the last 3 NFP prints; ADP (this month); initial claims (mean of the last 4 weekly prints); continuing claims (latest); ISM manufacturing employment; ISM non-manufacturing employment; Philadelphia Fed employment; CB consumer confidence; JOLTS openings; Chicago PMI; Michigan sentiment; previous unemployment rate.
- **CPI m/m (and core):** previous print of the same series; mean of the last 3; Cleveland Fed nowcast for the reference month (latest before release); PPI m/m and core PPI m/m (latest); import price m/m (latest); ISM manufacturing prices; ISM non-manufacturing prices; Michigan 1-year inflation expectations; **retail gasoline % change** (reference-month mean vs the prior month, EIA weekly via FRED GASREGW, validated 2026-11-29; each week usable from its date + 1 day); WTI % change (same construction, FRED DCOILWTICO, date + 1 day).

## Methods (fixed)
- M0 persistence: A ≈ previous print; and mean of last 3.
- M1 Lasso on standardised inputs (missing values → training median), alpha by time-ordered 5-fold CV inside the fit window.
- M2 gradient boosting (LightGBM, 200 trees, depth 3, learning rate 0.05, min 10 per leaf), permutation importance on the check window.
- Fit window **2015-2020** (releases Apr-Dec 2020 excluded from fitting: COVID swings of millions of jobs; reported separately); **check window 2021-2024**, out of sample.
- Report per release: out-of-sample R² of M0/M1/M2 for A and for B; Lasso coefficients (sign, size); permutation importance; and the **"under-used" list**: inputs whose standardised importance for B exceeds that for A, with the same sign in both windows.

## Pass criteria (what counts as "found")
An input is recorded as **"used by forecasters"** if it has a non-zero Lasso coefficient for A in the fit window AND positive permutation importance for A in the check window AND M1 or M2 beats M0 out of sample for A.
An input is recorded as **"under-used" (step-2 candidate)** if it is non-zero for B but zero for A, or its B importance exceeds its A importance by > 50%, in BOTH windows.
Nothing in FXR-3 is a trading edge; step 2 needs its own pre-registration and the FX price data rules (2021+ prices sealed).
