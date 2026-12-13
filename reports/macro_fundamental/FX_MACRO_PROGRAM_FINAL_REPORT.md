# FX Macro/Fundamental Program - Final Consolidated Report (2026-09-26)

**Question asked (owner directive):** does a point-in-time fundamental state (theory -> state -> relative state -> price/regime -> execution -> cost) identify stable, out-of-sample, cost-surviving FX opportunities? Success = such a relationship; failure to find one is a valid result.

## What was built
- **Framework:** `FX_MACRO_MODEL_MAP.md` (17 models with mechanism, weaknesses, PIT feasibility, falsifiers), `FX_FUNDAMENTAL_STATE_SPEC.md` (8 currencies x 14 dimensions), RESEARCH_RULES.md v2.0 -> v3.2 (macro-first architecture, section 0.8).
- **Primary-source data on disk (`data/macro_fundamental/`):** BIS policy rates (daily, 25 economies) and real effective exchange rates; ECB reference rates for 25 currencies (1999-2026); daily 2-year government yields (USD, EUR, GBP, JPY, CAD, CHF from 1999-2005; AUD from 2013; UST, BoC, ECB, BoE, MoF Japan, SNB, RBA); OECD monthly rates/CPI/unemployment (to 2024-01); RBA market-economists' forecasts located on DBnomics (unused).
- **Screens:** 30 pre-registered tests (`scripts/macro_*.py`, results `reports/macro_fundamental/MACRO*_*.md`, ledger `reports/RESEARCH_LEDGER.md`). Refresh/monitor: `scripts/macro_refresh_and_retest.py`.

## Results by dimension (verdict)
| Dimension / state | Verdict |
|---|---|
| Policy stance (level, direction), rate expectations (2y priced path, 2y shifts, shocks), yield curve | NULL: priced the same day (corr +0.2 to +0.6), no forward lead; signs flip by era |
| Inflation, labour | NULL |
| Valuation (PPP, BIS REER; wide-universe value) | NULL: reverted 2015-20, continued 2021-26; wide-universe 'failure' is turnover cost, gross ~0 |
| Commodity terms of trade, risk regime (VIX) | NULL: contemporaneous only |
| 'Currency behind its fundamentals' gap | NULL after naive baseline (it was 3-month reversal, which fades then flips) |
| Consensus-free release reaction (318 NFP/CPI/FOMC events) | NULL |
| Flow calendar (month-end rebalancing, London 4pm fix) | NULL |
| Divergence -> FX volatility (beyond vol persistence) | NULL |
| Fed-regime explanation of era flips; adaptive factor allocation | NULL (flips behave like noise; adaptive worse than static) |
| Carry rules (large-differential; crash filter; alternative constructions) | NULL; rule failed held-out CHF, AUD and a fresh decade; VIX crash filter rejected |
| Widened universe G10 + EM (25 currencies) | no larger net premium; only interest income survives, cost-dependent |

## The only positive structure: an interest-income (carry) premium, not a forecast
- Simple top-2/bottom-2 of the 8 majors by policy rate, monthly, trailing-vol scaled to 5%: all-sample SR 0.45 (t 2.3), post-2010 0.34 (t 1.4), max DD -20% (2008), negative skew. Significant only before 2008.
- **G10-only tercile carry (10 currencies) is the most cost-robust version:** post-2010 mean +0.05 to +0.12%/m for swap markups from 1.5x the assumed level down to zero (SR 0.18-0.39), because its turnover and markup burden is small; adding EM does not help and turns negative if the EM swap markup exceeds about 1.5%/yr (ALL-25 post-2010 breakeven; SR 0.40 at zero markup, 0.03 at the pre-registered 1.5%/yr, negative above). Monthly turnover cost is negligible.
- A static equal-weight sleeve of carry (with income), momentum and value has SR 0.25 (max DD -8.6%) in the 8 majors but is negative in the wide universe; not significant.

## Cross-cutting lessons (now standing rules)
1. Every candidate must beat a naive baseline (reversal/momentum/vol persistence).
2. Test frozen rules on held-out currencies AND a fresh time period; carry rules failed all three.
3. Fundamental information is priced within the day; what looks predictive in-sample is era-specific or cost-driven.
4. Cost assumptions decide EM results; obtain the broker's real swap/financing rates before any EM carry claim.
5. Carry income must be reported separately from spot.

## Boundary and what would change the answer
Not testable with free data: consensus-surprise chains, OIS-implied policy paths, order flow, options, real broker swap/spread tables. Of these, only the broker swap/financing table is quick to supply and would decide the EM carry question. A ~0.8-1.4%/yr G10 carry sleeve is small; whether it is worth operating is an owner decision (Stage 3), not a research result.

## Bottom line
Sixteen-plus dimensions and 30 screens later, no fundamental state gives a stable, out-of-sample, cost-surviving predictive edge in FX spot on free public data; the one dependable return source is a modest carry premium. This is reported as the honest result of a search for an edge, not as a reason to declare one.

## Pipeline validity (positive controls, so the nulls are not just bugs)
- **Sign/timing controls:** every state was checked for the expected same-window relationship before its forward test: rate-expectation shifts vs same-week FX +0.30, commodity vs commodity currency +0.6, risk (VIX) vs haven-minus-risk basket +0.40, shock-day same-day signed move +0.20 (hit 61%). All have the correct sign, so currency-strength conventions, ECB fixing alignment and unit handling are right; the forward tests use the same series.
- **Known-result reproduction:** the classic carry factor built by the same code earns SR ~0.55 (spot only) / ~1.0 (with income) in 2000-2007 and decays afterwards, momentum/value are small and unstable, and G10 carry is the most robust version, all in line with the published factor literature (carry premium strongest before 2008, crash skew, post-2008 erosion). A pipeline that recovers the documented pre-2008 carry premium is unlikely to be systematically hiding a large effect elsewhere.
- **Point-in-time discipline:** market-priced series lagged one observation; official statistics lagged 2 months; nothing revised is used except where disclosed (OECD unemployment).
- **Known limits:** monthly and daily ECB fixings (14:15 CET), not tradeable bars; overlapping horizons make bootstrap p-values optimistic (which makes the nulls safer, not weaker); policy rates rather than broker swaps; no consensus or OIS data.
