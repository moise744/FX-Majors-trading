# MACRO-5: valuation (BIS real effective exchange rates) - replication of MACRO-4 PPP on a longer, fresher window

**2026-09-26** · `scripts/macro_test_reer_valuation.py` · BIS narrow REER (primary source, monthly to 2026-08), ECB fixings; state lagged 2 months; dev 2015-20 / val 2021-25 / oos = state dates from 2024-07 (new since MACRO-4).
**Pre-registered:** (a) -(36m REER change X - Y), (b) -(deviation from trailing 60m mean, X - Y); both expected POSITIVE (real appreciation reverts); h = 6, 12 months.

| State | h | Dev mean (hit) p | Val mean (hit) p | OOS 2024-07+ mean (hit) |
|---|---|---|---|---|
| 36m change | 6 | +1.21% (.578) 0.011 | -0.76% (.430) 0.021 | -0.81% (.417) |
| 36m change | 12 | +1.97% (.593) 0.034 | -1.49% (.409) 0.001 | -1.86% (.379) |
| 60m deviation | 6 | +1.03% (.568) 0.042 | -0.59% (.459) 0.059 | -0.72% (.440) |
| 60m deviation | 12 | +1.94% (.596) 0.057 | -1.27% (.414) <0.001 | -1.68% (.386) |

**Per-year (h=12):** 2015 +4.9%, 2016 +2.8%, 2017 +0.6%, 2018 -0.8%, 2019 +1.2%, 2020 +3.1% | 2021 -2.5%, 2022 +0.4%, 2023 -2.1%, 2024 -1.8%, 2025 -1.4%. Leave-one-currency-out full-sample means stay small and positive (+0.03% to +0.94%), i.e. pooled 2015-2025 there is almost nothing.

**Reading.** In 2015-2020 real appreciation reverted (as the model predicts); from 2021 through the fresh 2024-26 window real-exchange-rate moves **continued** instead (USD real strength, JPY real weakness persisted). Both regimes are individually "significant" with opposite signs, so this is **sign instability, classified NULL** (same rule used for v19.20 lag-1 autocorrelation), and it **downgrades MACRO-4's PPP MARGINAL to NULL**: MACRO-4's validation (2021-2023) was too short and JPY-CPI-truncated to expose the reversal that the longer BIS series shows. Bootstrap p-values are overconfident (monthly observations at 6-12m horizons overlap heavily); the sign flip, not the p-values, is the finding.

**What this teaches the program.** Slow valuation states are regime-dependent: they carry information when the global regime is mean-reverting (2015-20) and mislead when a trend regime dominates (2021-26). That is consistent with the model map's prior (PPP/BEER are slow anchors at best). It also flags the central design question for the next phase: a fundamental state may need to be *conditioned on the regime that decides whether it mean-reverts or trends*, but a regime split built after seeing this result would be post hoc; it must be independently motivated and pre-registered.

Classification: **NULL (sign instability); MACRO-4 PPP reclassified NULL.** Not logged against any variant budget.
