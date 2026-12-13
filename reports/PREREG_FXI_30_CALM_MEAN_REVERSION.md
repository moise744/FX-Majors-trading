# PRE-REGISTRATION FXI-30: mean reversion on the 7 USD majors only in calm volatility regimes (2015-2020 discovery → V1 one-shot) (2026-11-21)

Written before any result of this conditioned strategy has been computed. **Disclosed prior knowledge:** FXI-29 reported that always-mean-revert over 9 series (incl. AUDNZD/EURGBP) made +142 bp/yr in 2015-2020; FXI-27 showed cross mean reversion decayed in 2021-2023 (trending). The calm-regime condition is motivated by economics (calm markets range, volatile markets trend on repricing) and by those results. The crosses are excluded, so **V1 2021-2023 is untouched for the 7 majors in this family**. Opposite-filter control required (lesson R20). Decay gate applies.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Economic | In calm regimes deviations are liquidity noise that dealers lean against; in turbulent regimes deviations are repricing that persists |
| Counterparty | Calm: flow chasers. Turbulent: faders fighting news-driven repricing |
| Prediction a noise pattern would not make | Calm mean reversion beats turbulent mean reversion per active day |

## Definitions (frozen; causal)

- **Series:** EURUSD, USDJPY, GBPUSD, USDCHF, USDCAD, AUDUSD, NZDUSD (Dukascopy daily log mid at 17:00 New York; FXCM as the second source).
- **RV60_d:** the standard deviation of the last 60 daily log returns. **Calm:** RV60_d below its median over the previous 252 FX days. Turbulent otherwise.
- **Mean-reversion position:** −sign(z_d) if |z_d| ≥ 1, else 0, with z = the 120-day z of the log price (as FXI-29).
- **Strategies:**
  - **C** = mean-revert on calm days only (else flat);
  - **T** = mean-revert on turbulent days only;
  - **A** = always mean-revert.
- **Daily P&L:** position × next-day log return − cost × |Δposition| (costs as FXI-29, bp: EURUSD 0.7, USDJPY 1.0, GBPUSD 1.0, USDCHF 1.2, USDCAD 1.2, AUDUSD 1.2, NZDUSD 1.5).
- **Portfolio:** the equal-weight mean of the 7.
- **Per-active-day mean:** the P&L divided by the share of days the strategy holds a position (for the C vs T comparison).

## Tests (one-sided, HAC with 20 lags; Holm across T1-T2)

- **T1:** the mean daily net of C > 0.
- **T2:** C's per-active-day mean > T's per-active-day mean (bootstrap of 20-day blocks, 2,000 draws).

**Discovery pass:** Holm p < .05, C positive in at least 4 of 6 years, the C − T per-active-day difference positive in at least 4 of 6 years, and the decay gate.

**Then V1 (2021-2023), one shot, only if discovery passes:** T1 and T2 one-sided p < .05 (Holm 2), and C net > 0 in at least 2 of 3 years.

**Reported:** A, the calm share, Sharpe, drawdown, per pair, and FXCM.

## No rescue

Windows (60 / 252 / 120), threshold and costs are frozen.
