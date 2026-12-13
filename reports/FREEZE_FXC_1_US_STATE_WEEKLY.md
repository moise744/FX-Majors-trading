# FREEZE FXC-1: US early-information state -> USD over the trading week (frozen 2026-10-07)

**Origin:** FXF-4 (family of 3; U5 MARGINAL: +7.6 bp/SD over 5 days, Holm .068, both halves positive, survives momentum). The state construction is copied unchanged from `scripts/fxf_4_us_early_state_usd.py` (sha256 prefix ea1d2b9e80f906dd). Discovery-family size for deflation: 3.

## Rule (frozen)
- **State:** Sz = the FXF-4 20-day US early-information state (claims, payrolls, Philly Fed first prints; GDPNow revisions; equal weights), z-scored against the prior 250 days, computed at **Monday 17:15 New York** (Tuesday if Monday is a US holiday).
- **Signal:** Sz > +1 = USD long; Sz < -1 = USD short; otherwise no trade.
- **Primary trade:** EURUSD (sell for USD long, buy for USD short), entered at Monday 17:15 New York at bid/ask, exited Friday 16:00 New York. Flat over the weekend.
- **Secondary (descriptive):** an equal-weight basket of the 7 USD pairs (0.01 lot each), same timing.
- **Costs:** measured spread with a 1.0-pip floor (EURUSD), release slippage n/a (no entry at a release). Swap: Monday, Tuesday and Thursday nights at 1x, Wednesday at 3x = 6 swap-days, using the policy-rate differential known at entry minus a 1%/yr markup.
- **Data layers:** US macro first prints and nowcasts + FX prices.

## Validation plan (one shot per set)
1. **V2 independent era 2015-2019 FIRST** (power about 75%, estimated from the discovery t of about 2.0 over about 183 independent weeks, scaled to about 260 weeks). Requires payroll first prints 2015-2019 (BLS archive) and Philly first prints 2014-2019 (ALFRED); claims and GDPNow are owned.
2. **V1 2024-2025 later** (power about 45%), or pooled with V3 2026+ when enough data exist.

**Pre-specified statistic:** the mean net pips per trade of the primary EURUSD rule, one-sided t-test, alpha .05.
- **PASS:** p < .05 and net > 0.
- The mechanism is credible (slow absorption of accumulated macro news), so one confirmation suffices for SUPPORTED; deployment still needs the §19 list.

## Falsification (stated now)
- The mirror rule (trade against the state) must lose.
- The 1-day version should stay about 0 (the effect is slow by hypothesis); a strong 1-day effect would contradict the slow-absorption mechanism.
- Randomly reassigning the weekly signals across weeks must not do as well (placebo, 1,000 shuffles; the real result must exceed the 95th percentile).

**Status: PROMISING / UNRESOLVED (VALIDATION PENDING), Level 1.**

## Result: V2 2015-2019, one shot (2026-10-07), `scripts/fxc_1_validate.py V2`
- 259 weeks, 93 trades (45 USD long, 48 short): **net -2.25 pips/trade** (ex-swap -0.37), median -6.2, win 49%, one-sided p .57 -> **FAIL**.
- By year: 2015 +0.9, 2016 -2.0, 2017 -8.2, 2018 +17.4, 2019 -7.9.
- Mirror -3.0 (both lose). Placebo 95th percentile +19.2, not beaten. rho(Sz, Monday->Friday USD) -0.016.
- **Data completion before the run (disclosed):** payroll first prints 2014-2019 were added from the BLS archive, including two releases missing from the archive index (2019-04-05 +196k, 2019-08-02 +164k), verified against the published text. Philly first prints were extended to 2013 (2015-05 schedule mismatch dropped, as frozen). No result was seen before the data was complete: the first launch stopped at price loading.
- **Status: REJECTED.** V2 is spent for this family. V1 is not used.
