# PRE-REGISTRATION FXI-45: is gold pulled toward $25 strikes on COMEX option-expiry days? (2015-2020 discovery) (2026-11-21)

Written before any expiry-day statistic has been computed. Not tested before (FXI-39 tested round levels on all days; this is the expiry-specific dealer-hedging prediction). Literature: Ni, Pearson and Poteshman (2005, JFE), stock prices cluster at strikes on expiry dates. New family. V1/V2 untouched; the decay gate applies.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Economic | Option dealers who are net long gamma hedge by selling rallies and buying dips around large-open-interest strikes; into expiry this pulls the price toward the strike ("pinning") |
| Counterparty | Option holders whose hedges are unwound at expiry; the dealers' hedging flow is non-speculative |
| Prediction a noise pattern would not make | The pull appears on **expiry days** and not on ordinary days at the same clock times |

## Definitions (frozen)

- **Expiry day:** the 4th-last US business day of each month (US federal holidays via the `holidays` package; COMEX monthly gold options terminate at 12:30 Chicago = 13:30 New York). 72 days 2015-2020.
- **Price:** gold mid, Dukascopy 1-minute, `detector.prepare` validity; the level at a time = the last valid mid within the previous 15 minutes. 2015-2020 only, asserted.
- **Distance:** D(t) = \|P(t) − 25 × round(P(t) / 25)\| / 25, in [0, 0.5].
- **Change:** ΔD = D(13:30 NY) − D(09:30 NY).
- **Placebo:** all other US business days 2015-2020, the same times.

## Tests (one-sided Welch; Holm across 2)

- **T1:** mean ΔD on expiry days < placebo (price moves toward the strike).
- **T2:** mean D(13:30) on expiry days < placebo (price sits closer to a strike at expiry).

**Pass:**
- both Holm p < .05;
- the expiry − placebo ΔD difference negative in at least 4 of 6 years;
- the decay gate (2019 + 2020 < 0).

**Reported:**
- a $50-strike version (descriptive);
- the trade: at 09:30 go toward the nearest $25 strike, exit at 13:30, costs = the spread + $0.07/oz;
- per year.

**Power:** 72 expiry days; ΔD sd about 0.2. A −0.06 difference gives t ≈ 2.5.

## No rescue

The grid ($25), the times and the expiry rule are frozen.
