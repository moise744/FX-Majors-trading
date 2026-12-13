# MACRO-27 / 28 / 29: widening the FX universe to G10 + EM (owner-approved 2026-09-26)

**Data (new, primary):** ECB reference rates for 25 currencies vs EUR (1999-2026), BIS policy rates (SGD has none) and BIS broad real effective exchange rates for the same economies. Universe fixed ex ante: G10 (USD, GBP, JPY, CHF, CAD, AUD, NZD, NOK, SEK, EUR base) + PLN, CZK, HUF, RON, TRY, ZAR, MXN, BRL, INR, IDR, KRW, MYR, PHP, THB, ILS; excluded: hard pegs (DKK, HKD, BGN), ISK (capital controls), CNY (managed), SGD (no policy rate). Scripts: `macro_fetch_wide_universe.py`, `macro_fetch_wide_bis.py`, `macro_test_wide_carry.py`, `macro_test_wide_factors.py`, `macro_test_reer_momentum_wide.py`.

**Cost model (pre-registered assumptions, decisive):** turnover 3bp (G10) / 15bp (EM) per unit; swap markup 0.5%/yr (G10) / 1.5%/yr (EM) on gross exposure; EM short-funding availability at retail brokers NOT modelled.

## MACRO-27: carry, top vs bottom tercile by policy rate, monthly, income included
| Variant | SR all (t) | SR post-2010 (t) | Max DD all |
|---|---|---|---|
| ALL 25 | 0.23 (1.2) | 0.03 (0.1) | -14% |
| G10 only | **0.37 (1.9)** | 0.25 (1.0) | -20% |
| EM only | 0.21 (1.1) | -0.20 (-0.8) | -24% |
| ALL ex TRY, BRL | 0.23 (1.2) | 0.18 (0.7) | -13% |
| ALL vol-targeted 5% | 0.13 (0.6) | -0.09 (-0.4) | -40% |
2000-07 is the only strong era (ALL SR 0.78, t 2.2; G10 1.09, t 3.1); 2008-14 and 2015-20 are ~0 or negative. Leave-one-currency-out post-2010 stays ~0 (removing TRY lifts it to +0.05%/m, t 0.9). **Widening does NOT enlarge the net premium; G10-only remains the best version.**

## MACRO-28: assumption sensitivity and the three factors in the wide universe
Carry post-2010 (ALL) by EM swap-markup scale: x0 **SR 0.40 (t 1.6)**, x1 (pre-registered) 0.03, x2 **-0.35**; all-sample x0 SR 0.57 (t 2.9), x1 0.23, x2 -0.10. **The whole widened premium is determined by the broker's actual EM swap markup, which I do not know.** Wide static 3-factor (carry + 12-1 momentum + REER value): all-sample SR -0.20, post-2010 -0.58; wide VALUE post-2010 -0.15%/m (t -3.1), MOM -0.03%/m; G10-only 3-factor SR 0.09 all-sample.

## MACRO-29: new hypothesis registered after seeing wide VALUE - 'REER momentum' (long highest 36m real appreciation)
Independent-subset checks fixed in advance (currency halves, EM vs G10, 24/48m lookbacks, cost x0/x1/x2). **Fails:** -0.13%/m (t -2.8) net, both halves negative, EM and G10 negative, all four eras negative; but with **zero costs the mean is -0.02%/m (t -0.5)**: the apparent negative VALUE/REER results are almost entirely turnover and markup cost, gross ~0. NULL (no gross signal in either direction).

## Conclusion
In the widened universe, no factor has gross alpha that survives assumed EM costs; carry's value is an interest-income premium whose net size is set by unknown swap markups. **The single fact that would settle it: the broker's actual long/short swap (or financing) rates and spreads for the EM pairs.** Not logged against any variant budget.

## MACRO-31: post-announcement drift after 1,800 policy-rate changes (25 currencies, 1999-2026) - NULL
`macro_test_policy_change_events.py`. Events: BIS policy-rate changes >= 0.25pp, de-clustered (one per currency per 20 days); forward window starts at the next day's fixing (announcement-day move excluded). Pre-registered: continuation (hike -> currency keeps strengthening), stronger for turning points. Result: all events h5 +0.08% (p .07, hit 51%), h20 +0.09% (p .23); **by era 1999-2007 / 2008-14 / 2015-20 / 2021-26 h5: +0.08 / +0.14 / +0.17 / -0.01%** (positive but tiny in the first three eras, zero since 2021); turning points (306 events) are not stronger (h5 +0.16%, p .10, hit 50%; h20 +0.19%, p .29); asymmetry: after cuts the currency keeps weakening (h20 +0.27% continuation), after hikes it gives back (h20 -0.12%). Magnitudes of 10-20bp, hit rates ~51%: **NULL** (policy changes are anticipated; the residual drift is too small to matter after EM costs). Not logged against any variant budget.

## MACRO-32: time-series momentum (trend following) in the wide universe - NULL
`macro_test_tsmom_wide.py`. Sign of the 12-1 month return of each currency vs EUR, vol-scaled to a 10% risk budget (cap 3x), monthly, turnover costs 3bp/15bp. Sharpe: **2001-07 ALL 0.48 (t 1.3; EM 0.58), 2008-14 -0.03, 2015-20 -0.26, 2021-26 0.23, post-2010 -0.02, all-sample 0.11 (t 0.6)**, max DD -16%. The literature pattern (positive before 2008, decays after) reproduces; no usable post-2008 trend premium in G10, EM or ALL. NULL. Not logged against any variant budget.
