# PRE-REGISTRATION FXI-33: does the gold/silver ratio mean-revert over weeks? (2015-2020 discovery) (2026-11-21)

Written before any ratio statistic has been computed and while silver 2019-2025 is being downloaded (Dukascopy XAGUSD, bid and ask; 2026 not fetched). New family (relative value, precious metals). V1/V2 untouched. Decay gate applies.

## Data validation first (must pass, else the study stops)

The silver 2015-2025 daily closes, checked like gold (6.53):
- monthly means vs the **World Bank Pink Sheet silver monthly average** (target median |dev| < 0.5%, max < 2%);
- no duplicates;
- spread sanity;
- minute jumps > 3% listed and explained;
- the 2018 → 2019 join between the old and new downloads checked for a level break (the last 2018 close vs the first 2019 close against gold's same-day move).

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Economic | Gold and silver share monetary demand; silver adds industrial demand. Their ratio swings with risk sentiment and reverts as relative positioning normalises |
| Counterparty | Momentum and speculative flows into one metal (silver squeezes, gold safe-haven rushes) |
| Prediction a noise pattern would not make | **The ratio reverts more than either metal alone** (specificity; lesson from FXI-27, where FX in general mean-reverted in 2015-2020) |

## Definitions (frozen; the FXI-27 construction)

- x_d = log(gold_d / silver_d), using daily last-valid mids at 17:00 New York.
- z_d = the 120-day z of x.
- F20_d = x_{d+20} − x_d.
- **T1:** the HAC (20) slope of F20 on z < 0 (one-sided).
- **T2 (specificity):** the ratio slope < the mean of the gold-alone and silver-alone slopes (the same construction on log gold and log silver), tested by a 20-day block bootstrap (1,000 draws).
- **Holm across T1-T2.**

**Pass:** both Holm p < .05, the T1 slope negative in at least 4 of 6 years, and the decay gate.

**Reported:**
- **the trade:** a dollar-neutral pair (short gold / long silver when z ≥ 1.5, the reverse when z ≤ −1.5), exit at z = 0 or after 40 days, costs = the measured spreads + $7 commission per leg-lot equivalent (gold $0.07/oz; silver $0.035/oz assumed);
- the random-entry placebo;
- dose;
- by year.

**Power:** about 1,500 overlapping days (about 75 independent 20-day periods), modest. A fail is "not shown at this n".

## No rescue

Windows and thresholds are frozen.
