# MACRO-14b/15: AUD held-out test, and the classic FX factors across four eras

**2026-09-26** · `macro_test_2y_frozen_aud_holdout.py`, `macro_test_classic_factors_eras.py`.

## New data
RBA daily Australian 2y government bond yield (DBnomics RBA/F2/FCMYGBAG2D, 2013-2026-09) now in `yields_2y_daily.csv` (AUD). DBnomics RBA also holds the **RBA "market economists' forecasts"** (cash rate, headline/underlying inflation, GDP, unemployment: median/mean/high/low by survey date and target quarter, 2001-2026): the first consensus data found; quarterly, so a surprise test on it would have only ~40-50 observations and is not run yet.

## Frozen carry rule on a second held-out currency (AUD)
Rule unchanged (|2y differential| >= 2.5pp, long higher yielder, 60d). Pairs with AUD, n=23 non-overlapping trades: spot -0.14% (hit 52%, p .85), total with carry income +0.55% (p .49). No spot edge (mostly JPYAUD; EURAUD -2.1%). Together with CHF (spot -0.95%) the rule fails both held-out currencies: the earlier positive result was yen-specific. NULL confirmed.

## Classic factors across eras (pre-registered textbook definitions, monthly, long top-2/short bottom-2 of 8, spot only)
| Era | Carry (policy rate) | Momentum 12-1 | Value (REER 36m) |
|---|---|---|---|
| 2000-2007 | +0.39%/m, t +1.5, SR +0.55 | +0.25%/m, t +1.0, SR +0.34 | -0.04%/m |
| 2008-2014 | -0.03%/m | -0.11%/m | +0.20%/m, t +0.5 |
| 2015-2020 | +0.10%/m, t +0.4 | -0.10%/m | +0.23%/m, t +0.9, SR +0.37 |
| 2021-2026 | +0.03%/m | +0.12%/m, t +0.5 | -0.25%/m, t -1.2, SR -0.50 |

**Reading.** No classic factor is significant in any era; carry and momentum were best before 2008 and have faded; value flipped sign in 2021-26. This is the wider record behind our nulls: simple, well-known fundamental/price factors in 8 major currencies have offered little stable spot alpha since 2008, so finding nothing in 2015-2026 is the expected result, not a data problem. Classification: informative baseline, no candidate. Not logged against any variant budget.
