# MACRO-12 / MACRO-13: daily 2-year-yield expectation states and the large-differential carry rule

**2026-09-26** · scripts `macro_fetch_2y_yields.py`, `macro_test_2y_expectation_state.py`, `macro_test_2y_level_dose_response.py`, `..._level_diag.py`, `..._level_carry_tail.py`, `..._frozen_chf_holdout.py`. **Data (all primary, market-priced, never revised):** US Treasury CMT, Bank of Canada Valet, ECB euro AAA spot curve, Bank of England, Japan MoF JGB, SNB Confederation bond (CHF ends 2025-07). AUD (RBA blocked) and NZD unavailable. Pairs among USD, EUR, GBP, JPY, CAD; dev 2015-20 / val 2021-25-06 / oos 2025-07+.

## MACRO-12 (pre-registered): does a shift in relative rate expectations lead FX?
- Sanity: contemporaneous corr of 5d 2y-differential change with 5d FX change = **+0.30** on average (min +0.09): expectation shifts ARE priced at the same time; timing/units validated.
- D20 (20d change in 2y differential, + expected): forward 5d / 20d ~0 (means +0.00% to +0.08%, hit 48-53%); 60d mixed (dev -0.03%, val +0.38% p .07, oos -0.59% hit .30). **NULL - no lead beyond concurrent pricing.**
- Level of the 2y differential (+ expected): dev -0.44% (hit .43) at 60d, val +0.60% (hit .68), oos +0.77% (hit .86). **Sign flips between eras: NULL as pre-registered.**

## MACRO-13 (pre-registered dose-response): level effect should be positive and larger when |differential| is large
h=60 signed mean (hit): 

| bucket | dev | val | oos |
|---|---|---|---|
| < 1.5pp | -0.31% (.44) | +0.44% (.64) | +0.55% (.92) |
| >= 1.5pp (primary) | **-1.11% (.43)** | +0.71% (.64) | +1.13% (.88) |
| >= 2.5pp (neighbour) | +0.79% (.66, p .03) | +0.93% (.64) | +1.69% (.83) |

Primary threshold FAILS in dev; the >= 2.5pp neighbour is positive in every block and beats its momentum baseline (+1.01% vs -0.21% on the same 740 pair-dates; +1.22% incremental). Non-overlapping (66 pair-trades): spot +0.94% (p .10), with carry income +0.79% total +1.70% per 60d (hit 71%, median +2.3%) but fat left tail (worst -13.4%: yen intervention Oct/Nov 2022, p5 -6%). Driven by JPY pairs (594 of 740 pair-dates; GBPJPY +1.6%, EURJPY +2.0%, USDJPY +0.85%), 5 of 8 years positive.

## Falsification test: frozen rule on the held-out currency CHF (MACRO-13d)
Rule frozen as: `|2y differential (prior day)| >= 2.5pp -> long the higher yielder, hold 60 trading days`. Applied to pairs containing CHF (never used to design it), 2015-2025-06, 49 non-overlapping trades: **spot -0.95% (p .05, wrong sign), hit 39%; with carry income total -0.23% (p .64), hit 51%.** The rule does not generalise beyond the currencies it was found on (CHF spot kept appreciating despite large negative differentials).

## Classification
MACRO-12 NULL. MACRO-13 large-differential carry: **NULL as a general fundamental rule; the effect is JPY-specific (BoJ yield-curve-control era and the resulting persistent yen weakness), and fails on the held-out currency.** Not adopted; not logged against any variant budget. Useful facts retained: (1) rate-expectation shifts are priced concurrently; (2) carry income (spot excluded) is a significant, separate return component that must be reported apart from spot direction; (3) any carry rule must be tested on held-out currencies before it is believed.
