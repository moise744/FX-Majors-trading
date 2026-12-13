# MACRO-3: is the carry-level state conditional on the VIX regime?

**2026-09-26** · `scripts/macro_test_carry_risk_regime.py`. Motivated by the MACRO-1 2026 observation (disclosed) and carry-crash-risk theory. **Pre-registered:** signed carry return positive when VIX(t-1) < its expanding median (CALM), zero/negative in STRESS; horizons 20 and 60 days; same statistic as MACRO-1; blocks dev 2015-20 / val 2021-25-06 / oos 2025-07..2026-09.

| h | block | CALM mean (n) | STRESS mean (n) |
|---|---|---|---|
| 20 | dev | -0.19% (180) | +0.30% (115) |
| 20 | val | -0.08% (74) | -0.01% (156) |
| 20 | oos | +0.13% (30) | +0.30% (29) |
| 60 | dev | -0.54% (180) | +0.73% (115) |
| 60 | val | -0.18% (74) | -0.08% (156) |
| 60 | oos | +0.54% (24) | +0.73% (27) |

**Reading.** The pre-registered ordering (CALM positive, STRESS not) is CONTRADICTED in development (CALM negative, STRESS positive, both with bootstrap p near 0 on heavily overlapping observations, so those p-values are overconfident) and null in validation; the fresh 2025-26 window is positive in both regimes, so VIX regime does not explain the 2026 carry result. Per-year: CALM sign is unstable (2016 +, 2017-2020 -, 2023 +, 2024 -, 2025 -/+); STRESS is mostly positive but flips in 2022 and 2025. Development STRESS strength is largely 2020 (n=45). **NULL, ordering contradicted.** The carry-level state has no stable relation to relative FX returns at these horizons, with or without a VIX split, and the 2026 positive episode remains unexplained rather than explained. Not adopted; not logged against any variant budget.
