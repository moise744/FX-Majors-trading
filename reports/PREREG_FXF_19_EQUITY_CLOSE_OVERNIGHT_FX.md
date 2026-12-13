# PREREG FXF-19: the US equity closing push → risk-currency reversal overnight (Asian hours), two-era

**Written 2026-10-18, before any FX outcome was joined to the signal.**

## Hypothesis and chain (§7)
- **Information:** the Nasdaq-100's last-half-hour move (15:29 close → 15:59 close NY). In the sibling MNQ program, this closing-auction push is reversed overnight, mostly in Asian hours (OER1, v23.99-v23.100; MNQ 2020-25; MARGINAL, absent in the 2016-19 CFD era).
- **Mechanism hypothesis:** the closing push is forced, liquidity-driven flow (rebalancing, MOC orders) rather than information. If risk currencies are also pushed by it (risk-on/off hedging), they too should mean-revert once that flow is gone.
- **Staleness and prior risk:** the equity effect itself is MARGINAL and era-dependent, so the prior is weak. The test is cheap and new.

## Signal
- E = Nasdaq-100 return 15:29 close → 15:59 close.
  - 2015-19: Dukascopy USATECH CFD (frozen-quote sessions dropped).
  - 2020-23: MNQ 1-minute bars (sibling project).
- **Trade** when |E| > the causal top tercile of the prior 250 sessions (minimum 120). **Direction = fade:** after an up push, risk-off.

## FX trade (equal-weight basket; each leg at its own measured spread + 0.2 pip)
- **Risk-off legs** (after E > 0): short AUDUSD, short NZDUSD, long USDCAD, short USDJPY, short USDCHF. After E < 0: the mirror.
- **Entry 17:15 NY**, after the 16:55-17:10 rollover window, so no swap is charged and the rollover spread is not crossed. **Exit 03:00 NY** the next morning, the end of the Asian session.
- Only Monday-Thursday evenings (never hold into the weekend).
- **Unit:** the per-night basket mean net in bp.

## Data and periods
- FX 2015-2023 in 4 sub-periods: 2015-17 / 2018-19 / 2020-21 / 2022-23.
- 2024-25 and 2026 are not loaded.

## PASS (all required)
1. pooled net > 0, one-sided p < .05;
2. net > 0 in all 4 sub-periods;
3. above the 95th percentile of a sign placebo (each night's direction randomised, 1,000 runs).

## Reported, not gated
- each leg's gross and net;
- the §16 cost stress;
- by year;
- the follow (non-fade) direction, which is simply the mirror.
- **Falsification:** the same rule triggered by the 13:29 → 13:59 Nasdaq move (not an auction). Should be weaker.

**If it passes:** freeze it as FXC-4 and run a power check before V1 2024-25.

**No rescue.**
