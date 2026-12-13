# MACRO Phase 1 synthesis (first historical-framework pass) - 2026-09-26

Eleven pre-registered screens (MACRO-1..11), all with dev 2015-2020 / validation 2021-2025 and, where data allow, a fresh 2025-07..2026-09 window. Data: BIS policy rates and real effective exchange rates (primary), ECB reference rates, OECD MEI, owned market series (WTI, copper, VIX). Scripts `scripts/macro_*.py`; ledger `reports/RESEARCH_LEDGER.md`.

| # | Dimension / state | Result |
|---|---|---|
| 1 | Policy stance level + direction | NULL (direction sign-negative, not adopted; carry positive only in 2026 YTD) |
| 2 | 10y yield direction, curve slope | NULL (dev-only wrong-signed; slope flips) |
| 3 | Carry x VIX regime | NULL, ordering contradicted |
| 4 | Inflation, labour, PPP (OECD) | INF/UNE NULL; PPP looked MARGINAL |
| 5 | BIS REER valuation (longer, fresher) | NULL, sign instability: reverted 2015-20, continued 2021-26; PPP downgraded |
| 6 | Commodity terms-of-trade state | NULL: priced contemporaneously (corr +0.6), no lead |
| 7 | Commodity state-vs-price gap | looked MARGINAL (all 36 neighbourhood cells positive) |
| 8 | Rate state-vs-price gap | looked MARGINAL (7/7 currencies, 11/12 years) |
| 9 | Naive-baseline check of the gap | **the gap effect is plain 63-day currency reversal; the fundamental leg adds nothing (C-A <= 0 for rates and CAD, AUD +0.17% n.s.)** -> MACRO-7/8 reclassified NULL for the fundamental claim |
| 10 | Reversal decomposed | USD-factor reversal weak; cross-sectional reversal +0.43%/60d in dev (hit .67), +0.11% val, **-0.52% (hit .16, p .01) fresh window**: the classic fading-then-flipping shape: NULL |
| 11 | Divergence -> FX magnitude, controlling trailing vol | NULL (S2 dev +0.05 p .08, ~0 after) |

## What this says (three kinds of claim)
- **Statistical evidence:** in 2015-2026, no simple, public, point-in-time macro state (policy, rates, inflation, labour, valuation, commodities, divergence) shows a stable, out-of-sample, incremental relationship with subsequent relative FX returns at 1-12 month horizons or with FX volatility beyond its own persistence. Each apparent lead either flipped sign between blocks, was contemporaneously priced, or dissolved under a naive baseline. This agrees with Meese-Rogoff/Rossi and with this program's earlier quant nulls.
- **Engineering judgement:** the naive-baseline test (MACRO-9) was the most valuable single step: two "consistent" candidates looked like the first coherent thread and were an artefact of a price effect. Keep it mandatory for every fundamental state.
- **Reasonable hypotheses (untested):** (a) fundamentals matter through *surprises versus expectations* (needs consensus and OIS-implied paths, not available free at daily history); (b) regime-conditional relationships (valuation reverts in low-vol/mean-reverting regimes) which would need a pre-registered, independently motivated regime variable; (c) positioning/flows (COT is lagged context) and event-window states around central-bank meetings.

## Limits (be honest)
Monthly OECD data end 2024-01; 28 pairs are 7 independent currencies; overlapping horizons inflate bootstrap p-values (reported as optimistic); Dukascopy spreads not used because these tests were state-existence tests (no candidate survived to the cost stage); 8+ screens on related data (multiple testing, no correction applied to nulls, which only makes nulls safer).

## Next (not yet started)
1. Acquire consensus/expectation data (surprise chain) and OIS-implied expected policy paths; without them dimension 5 stays a proxy.
2. Pre-register one regime-conditional test only if motivated independently of these results.
3. Keep the frozen states appending out-of-sample data (ECB, BIS, WTI/copper refresh) and re-run the frozen scripts periodically.
4. FX_H52 (volatility classifier) remains the only validated price-layer component; it is a magnitude tool, not a direction signal.

## Addendum (same day): expectation dimension with primary daily 2y yields (MACRO-12/13/14)
Primary-source daily 2y yields for USD, EUR, GBP, JPY, CAD (CHF to 2025-07) were acquired. Results: rate-expectation shifts are priced concurrently (5d corr +0.30; on shock days the same-day signed FX move is +0.20%, hit 61%) with **no forward lead** at 1/5/20 days (MACRO-14: h5 dev -0.06% vs val +0.13% p .01 vs oos +0.18% p .03 = sign flip, ~13bp gross, NULL); the 2y-differential level flips sign between eras; a large-differential (>=2.5pp) carry rule looked good (+1.7%/60d including carry income, beats a momentum baseline, positive in every block) but is JPY-dominated and **failed the frozen held-out-currency test on CHF** (spot -0.95%, total -0.23%) -> NULL. Detail `MACRO12_13_2Y_EXPECTATION_AND_CARRY_RESULTS.md`. Fourteen screens in total; the conclusion of the synthesis is unchanged and now covers the expectation dimension with proper daily market-priced data. The only remaining untested class is *consensus-based surprise* (requires paid/consensus data) and pre-registered regime-conditional states.

## Addendum 2 (2026-09-26): risk-sensitivity dimension and closing assessment (MACRO-16)
MACRO-16 (`macro_test_risk_regime_haven_basket.py`): 5-day change in VIX (prior close) vs the next 5/20-day move of a haven-minus-risk basket (JPY, CHF minus AUD, NZD, CAD): same-window correlation **+0.40**, forward signed means +0.03% (5d) and -0.08% (20d), hit 46-59%, no block significant, per-year signs mixed. **NULL: risk regime is priced contemporaneously with no forward lead**, exactly the pattern of commodities (+0.6), rate expectations (+0.3) and policy shocks (+0.2).

**Closing assessment of the macro-first program on free primary data (16 screens).** Fundamental information reaches FX prices within the same day in every dimension we could measure, and what remains predictive in-sample is either price reversal (which fades and flips), a single-currency regime (yen), or an era effect (2000-07 carry/momentum, 2015-20 valuation reversion). No state survived dev/validation/fresh-window, a naive baseline, and a held-out currency. The result is a well-documented negative, consistent with Meese-Rogoff/Rossi and with the classic factor record across eras. Untested classes (consensus surprise, OIS-implied paths, order flow, options) need data not available free; they are the honest boundary of this study, not evidence of an edge. Recommended: keep `scripts/macro_refresh_and_retest.py` as a low-cost monitor; buy/obtain consensus and OIS data only if the owner wants the surprise chain tested; otherwise treat FX spot as an efficient market for public-information strategies and put research effort where a documented validated component exists (volatility/magnitude, FX_H52) or on another instrument.
