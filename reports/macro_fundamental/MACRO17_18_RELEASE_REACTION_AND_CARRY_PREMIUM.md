# MACRO-17 / MACRO-18: consensus-free release reaction, and the income-inclusive carry premium

**2026-09-26** · `macro_test_release_reaction_reversal.py`, `macro_test_carry_income_inclusive.py`.

## MACRO-17 - the market's own 5-minute reaction as the surprise measure (no consensus needed)
318 scheduled US events 2015-2025 (NFP 117, CPI 114, FOMC 87; 08:30 / 14:00 ET, DST-aware), EUR/USD, GBP/USD, USD/JPY 1-minute data with real spreads; reaction R = P(t+5m)/P(t-1m), secondary S = next 60 minutes; one observation per event (mean of 3 pairs, USD-strength terms). Mean |R| = 20bp, mean spread cost 0.5bp. Pre-registered prior (from FX_H7): reversal.
| Set | dev 2015-18 (fresh vs FX_H7) | val 2019-25 |
|---|---|---|
| All | continuation +0.001% (p .94) | -0.004% (p .83) |
| NFP | -0.055% (hit .46, p .11) | -0.012% (hit .46, p .62) |
| CPI | +0.013% | +0.017% |
| FOMC | +0.069% | -0.022% |
Fading the reaction net of spread: all events -0.6bp / -0.1bp (n.s.); NFP-only +5.0bp dev, +0.7bp val (p .14 / .77); big-reaction tercile fade-net -3.9bp / -3.0bp. **NULL.** The NFP reversal lean is sign-consistent in three blocks (FX_H7's two and this fresh 2015-18) but is 2.5bp per trade across ~117 events, i.e. economically negligible, and CPI and FOMC do not share it.

## MACRO-18 - carry PREMIUM with interest income (MACRO-15 was spot-only)
Monthly, 8 currencies vs EUR, long top-2 / short bottom-2 policy rate, equal weight; spot + interest income - costs (3bp per leg on turnover + 0.5%/yr swap markup on gross exposure).
| Era | Spot | Income | Net (SR, t) | Max DD |
|---|---|---|---|---|
| 2000-07 | +0.39%/m | +0.42%/m | +0.72%/m (1.01, 2.9) | -9.5% |
| 2008-14 | -0.03%/m | +0.29%/m | +0.18%/m (0.13, 0.4) | -46.7% |
| 2015-20 | +0.10%/m | +0.18%/m | +0.19%/m (0.32, 0.8) | -12.8% |
| 2021-26 | +0.03%/m | +0.27%/m | +0.21%/m (0.36, 0.9) | -9.6% |
| All | +0.14%/m | +0.30%/m | +0.35%/m (0.40, 2.1) | -51.7% |
Vol-scaled to 5% target (cap 3x): all-sample SR 0.45 (t 2.3), max DD -19.8%, 2008-14 -14.5%; per era SR 0.93 / -0.07 / 0.31 / 0.52. Negative skew (-0.7 to -1.2); worst months Sep 2008 (-20%), Dec 2008, Apr 2010, Aug 2011.
**Reading.** Interest income, not spot prediction, is the positive component: net positive in all four eras, but significant only for 2000-07; post-2008 the premium is small (SR 0.3-0.4, t about 1) and comes with crash risk. This is a known risk premium, not a predictive edge. Classification: **MARGINAL (structural premium; not alpha)**. Caveats: policy rates, not actual broker swaps; assumed markup; only 8 currencies; assumed cost model; the whole all-sample significance is the pre-2008 era.

## MACRO-19 - pre-registered VIX crash filter for the carry premium: REJECTED
`macro_test_carry_crash_filter.py`. Rule fixed in advance: hold carry only if prior-month-end VIX <= its expanding q-quantile (primary q=80; 70 and 90 reported), else flat; also a half-exposure variant. Result (all-sample, net): unfiltered SR 0.40, maxDD -52%, worst month -20.4%; F(80) SR 0.26, maxDD -43%, **worst month still -20.4%**; F(70) SR 0.28; F(90) SR 0.36; HALF variants 0.34-0.39; in 2008-14 F(70/80) turn the mean negative (-0.08/-0.21%/m). The filter skips 39 of 331 months but cannot help the crash months: September 2008 began from a calm month-end VIX, so a prior-level filter reacts after the loss. **Only trailing realised-volatility scaling helped drawdown** (maxDD -19.8%, worst month -7.2%, SR 0.45), consistent with vol clustering (the validated FX magnitude structure). Post-2010 the premium itself is weak: unfiltered SR 0.34 (t 1.4), vol-scaled SR 0.34 (t 1.4); 2021-26 SR 0.36-0.52 (t about 1). **Conclusion: the carry premium is real in aggregate but not statistically distinguishable from zero since 2008; the crash-timing rule does not work; vol-scaling is the sole risk control. Classification of the filter: REJECTED; premium stays MARGINAL.** Not logged against any variant budget.
