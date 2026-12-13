# PRE-REGISTRATION FXENG-9: the GLD-premium → silver signal with the owner's rules (a stop always, $15 risk): a wide safety stop (engineering, both eras, descriptive) (2026-11-22)

Written before any result of this variant has been computed. The signal is frozen (FXI-67). FXENG-7 showed that tight stops/trails (2N/3N trail) destroy it. This is a **new, pre-registered variant**, not a rescue: one stop width, chosen from the silver volatility before looking.

## Rule (frozen)

- **Entry:** z > 1.5 → long, z < −1.5 → short silver at the 17:00 NY close of the FX day after the archive day (the FXENG-7 daily-bar convention). Non-overlapping.
- **Safety stop:** 3 × N from the entry (N = silver ATR20 of daily mid bars), fixed, no trail. Checked on the daily high/low; filled at the stop or at the open if gapped beyond it.
- **Exit:** at the close after 5 FX days if the stop is not hit.
- **Size:** units = $15 / (3 × N) oz (the stop = $15).
- **Costs:** half spread at entry/exit + 1 bp commission + financing (long Fed funds + 2.5%, short 2.5%).

## Reported (both eras: 2006-14 and 2015-25)

- **Per trade:** mean R (R = 3N), stop-hit rate, win rate, best/worst.
- **Comparison:** vs H5 (no stop) on the same trades.
- **Money:** $/yr at $15 risk (with the position size implied); the max drawdown in $.

## Decision rule

The variant is **acceptable to the owner's rules** if its mean R in 2015-25 is ≥ H5's mean R − 0.02 R (the stop costs little). Otherwise the stop is documented as harmful for this signal.

## No rescue

3N is frozen.
