# PRE-REGISTRATION FXI-29: regime switching — mean-revert in range climates, follow trends in trending climates (2015-2020 discovery) (2026-11-21)

Written before any regime-switch return has been computed. Motivation: FXI-27 (range trading worked in 2015-2020 and weakened in trending 2021-2023) and the owner's request for state-conditioned technicals. The regime measure is a classic, published statistic (the Lo-MacKinlay variance ratio), not fitted to our results. New family. V1/V2 untouched. Decay gate applies.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Economic | In range climates (mean-reverting returns) prices overshoot and come back (liquidity providers lean against flows); in trending climates (persistent macro repricing, e.g. hiking cycles) prices keep going (slow-moving real money) |
| Counterparty | Range climate: momentum chasers. Trend climate: faders fighting a repricing |
| Prediction a noise pattern would not make | The correct assignment (fade in a range, follow in a trend) beats the **opposite assignment** clearly |

## Universe and data

9 daily series (last valid minute of each FX day, 17:00 New York): EURUSD, USDJPY, GBPUSD, USDCHF, USDCAD, AUDUSD, NZDUSD, plus the synthetic crosses AUDNZD and EURGBP. Dukascopy mids, with FXCM as the second source. 2015-2020 for discovery (the 2014 warm-up is unavailable, so signals start after their windows fill).

## Definitions (frozen; all causal, known at the close of day d)

- **Regime:** VR_d = Var(non-overlapping 20-day log returns) / (20 × Var(daily log returns)), both over the 240 FX days ending at d (12 twenty-day blocks). **Range climate: VR_d < 1. Trend climate: VR_d ≥ 1.**
- **Range rule (mean reversion):** z_d = the 120-day z of the log price. Position = −sign(z_d) if |z_d| ≥ 1, else 0.
- **Trend rule (time-series momentum):** position = sign(the 60-day log return).
- **Regime-switch strategy S:** use the range rule when VR < 1, the trend rule when VR ≥ 1.
- **Opposite strategy O:** the trend rule when VR < 1, the range rule when VR ≥ 1.
- **Daily P&L per series:** position_d × the log return d → d + 1 − cost × |position_d − position_{d−1}|.
- **Costs (bp per unit position change; assumed retail spread + $7 commission):** EURUSD 0.7, USDJPY 1.0, GBPUSD 1.0, USDCHF 1.2, USDCAD 1.2, AUDUSD 1.2, NZDUSD 1.5, EURGBP 1.4, AUDNZD 2.4.
- **Portfolio:** the equal-weighted mean across the 9 series.

## Tests (one-sided, HAC with 20 lags; Holm across T1-T2)

- **T1:** mean daily net of S > 0.
- **T2:** mean daily net of S − O > 0 (the opposite-assignment control).

**Pass:** Holm p < .05, the yearly S net positive in at least 4 of 6 years, the yearly S − O positive in at least 4 of 6 years, and the decay gate (2019 + 2020 sum > 0 for both).

**Reported:**
- the components (always-range, always-trend) for comparison;
- the share of days in each regime;
- the per-series breakdown;
- Sharpe, maximum drawdown, the worst month;
- the FXCM reproduction.

## Interpretation (stated now)

- **Pass:** a regime-aware technical system that is robust to the climate shift that killed the single rules. Next: V1 one shot, then V2 and an engineering study.
- **T1 passes, T2 fails:** the profit comes from one component, not from the regime switch.
- **Both fail:** the variance-ratio climate does not separate the regimes usefully.

## No rescue

The regime definition (240-day window, 20-day horizon, threshold 1), the rules, windows, costs and tests are frozen.
