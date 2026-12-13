# PRE-REGISTRATION F6: forward test of mean reversion in turbulent regimes, 7 USD majors, from 2026-12-01 (2026-11-21)

Origin: FXI-30 (RESEARCH_RULES.md 6.83) found the **opposite** of its prediction: mean reversion paid more on turbulent days (+106 bp/yr, Sharpe 0.43) than on calm days (+35). This fits the liquidity-provision literature (Nagel 2012: reversal returns rise with volatility) but is **post hoc**. The held-out years were not used: V1 power would be about 0.2 and V1+V2 about 0.3 for a Sharpe of about 0.4, too low. **Forward only.**
- **Rule (frozen):** FXI-30 strategy T: on days when the 60-day realised volatility is at or above its previous-252-day median, take −sign(z) for |z| ≥ 1 (z = the 120-day z of the log price), else flat. The 7 majors, equal weight, daily rebalancing, the FXI-29 costs plus $7/lot commission. Dukascopy, with FXCM as the second source.
- **Checkpoints:** 24 months (one-sided α .02) and 48 months (α .03). Slow strategy; long horizon.
- **Pass:** net > 0 at α, both sources the same sign, and turbulent per active day > calm per active day.
- **Nothing is traded before a pass.**
