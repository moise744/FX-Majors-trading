# MACRO-1 — Monetary-policy state vs subsequent relative FX returns (first historical-framework test)

**Date:** 2026-09-26 · **Script:** `scripts/macro_test_policy_state.py` · **Data:** BIS central-bank policy rates (daily, via DBnomics; end 2025-07), ECB 14:15 CET reference rates (all 8 currencies, one clock, EUR=1) · **Costs:** none applied (state-existence test; costs come later).

## Pre-registered (before results)
- **Level state** L(X,Y) = policy rate X − Y. Expected sign **positive** (carry / higher-rate currency outperforms).
- **Direction state** D(X,Y) = 63-day change in policy rate X − Y. Expected sign **positive** (tightening vs peers → appreciation; Taylor-rule/overshoot literature).
- Horizons **5, 20, 60 trading days** (a grid, not chosen). All 28 pairs of USD, EUR, GBP, JPY, CHF, CAD, AUD, NZD. Sampled every 5th business day. Statistic per date = mean over pairs of sign(state) × forward relative return; block bootstrap. Dev 2015–2020, validation 2021–2025-06.

## Result
| State | h | Dev mean (p) | Val mean (p) | Dev hit | Val hit |
|---|---|---|---|---|---|
| Level | 5 | −0.011% (0.61) | −0.001% (0.96) | .507 | .518 |
| Level | 20 | −0.068% (0.52) | −0.022% (0.80) | .497 | .499 |
| Level | 60 | −0.161% (0.56) | −0.102% (0.67) | .491 | .489 |
| Direction | 5 | −0.015% (0.85) | −0.033% (0.42) | .488 | .494 |
| Direction | 20 | −0.093% (0.65) | −0.193% (0.11) | .490 | .457 |
| Direction | 60 | −0.131% (0.76) | −0.289% (0.49) | .501 | .450 |

## Reading
- **NULL for the pre-registered signs.** No cell significant; hit rates sit at 45–52%. The level (carry) state has essentially no pooled forward information over 2015–2025, which is consistent with carry being crash-compensation with weak average drift at these horizons, and with policy rates alone being already priced in.
- **A disclosed, non-escalated texture:** all six Direction cells are *negative* (opposite to the pre-registered sign), and the magnitude grows with horizon in both blocks (val 20d p=0.11, hit .457). Reasonable hypothesis only: relative tightening is priced ahead of the move (rate expectations lead actual policy changes), so the *actual* change is a lagging confirmation, and any reversal may reflect delayed-overshoot dynamics. This is not adopted as a reversed hypothesis (Part I §12 discipline: no flipping after seeing results); a reversed-sign test would need to be a new, independently motivated hypothesis, ideally using *expected* policy paths (OIS/futures) rather than realised rate changes.
- **Limits:** pooling 28 highly overlapping pairs gives few independent observations (7 free currencies); realised policy changes are a lagging proxy of the rate-expectation dimension; policy-rate data ends 2025-07 in the mirror.
- **What this does and does not say:** one dimension (policy stance), one operationalisation. It says nothing about the other 13 dimensions or their combinations.

## Next
Rate-expectation proxy (2y sovereign yield changes / spreads) for non-USD currencies; growth/inflation surprise dimensions; combinations only after each dimension is examined on its own.

Classification: **NULL** (level and direction, as pre-registered). Not logged against any variant budget.

## Addendum (same day): refreshed BIS data through 2026-09-22 and a genuinely fresh out-of-sample window
Direct BIS SDMX (stats.bis.org) replaced the stale mirror, extending policy rates to 2026-09. The frozen hypothesis was NOT changed; a third block `oos` = 2025-07 to 2026-09 was added (data that did not exist when the test was written).
- **Level (carry) state, OOS:** positive and significant at every horizon (h5 mean +0.059% p=0.04, hit .546; h20 +0.215% p=0.0007, hit .575; h60 +0.645% p<0.001, hit .607; n=62/59/51, heavy overlap, ~14 months). Dev and validation stay null at every horizon.
- **Replication check (per-year signed mean, h=20/60):** the sign alternates across 2015-2025 (e.g. h60: 2015 -1.2%, 2016 +1.2%, 2017 -0.7%, 2018 -0.2%, 2019 -0.4%, 2020 +0.7%, 2021 +0.3%, 2022 -0.5%, 2023 +0.4%, 2024 -0.1%, 2025 -0.3%, 2026 +0.75%). Only 2026 YTD is strongly positive.
- **Direction state, OOS:** no effect (p 0.29-0.99); direction stays null-to-negative across dev and validation.
- **Classification: NULL for the pre-registered dev/validation test; the 2026 carry result is a single-episode positive (dev-null / val-null / fresh-window-significant, the shape Part I §10 treats as suspicious), consistent with carry paying in calm, low-volatility, high-differential regimes.** Not adopted. Kept as an append-only watch item: if carry-level state stays positive as data accumulate AND a risk-regime conditioning (dimension 10/13) explains when it works, it becomes a genuinely new, pre-registered regime-conditional hypothesis.
