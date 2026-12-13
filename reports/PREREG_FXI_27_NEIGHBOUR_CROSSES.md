# PRE-REGISTRATION FXI-27: do "neighbour" crosses (AUD/NZD, EUR/GBP) mean-revert over weeks? (2015-2020 discovery) (2026-11-21)

Written before any cross statistic has been computed. Relative value (Review 4: a longer holding period makes the move large relative to costs). The gold/silver ratio is DATA-LIMITED (silver owned only to 2018). New family. V1/V2 untouched. Decay gate applies.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Statistical | When AUD/NZD (EUR/GBP) is stretched from its 120-day average, does it move back over the next 20 trading days? |
| Economic | Closely linked economies (trade, rates, commodity exposure) keep their relative value within a band; shocks to one side overshoot and then partly reverse as the other side follows |
| Counterparty | Momentum and macro flows that push the cross beyond its fundamental band; the carry/relative-rate flows of real-money investors |
| What makes them wrong | Overextension relative to the closely linked economy |
| Execution | Daily decisions at the 17:00 New York close; holding for weeks; retail cross costs (assumed: AUD/NZD 2.0 pips spread + $7 commission ≈ 2.6 pips round trip; EUR/GBP 0.5 + $7 ≈ 1.2 pips; disclosed assumptions) |
| Prediction a noise pattern would not make | The reversion grows with the stretch (dose), and is present in both halves of the sample |

## Data and definitions (frozen)

- **Crosses** are built from Dukascopy mids (research use, RESEARCH_RULES.md §4): AUDNZD = AUDUSD / NZDUSD; EURGBP = EURUSD / GBPUSD. Daily value = the last valid minute of each FX day. 2015-2020 only (asserted).
- **Signal:** x_d = log cross; z_d = (x_d − mean of x over the 120 FX days ending at d) / the standard deviation over the same 120 days.
- **Outcome:** F20_d = x_{d+20} − x_d.

## Tests (per cross; one-sided; Holm across the 2)

- **T:** OLS slope of F20 on z (all FX days, HAC with 20 lags) < 0.

**Pass:** Holm p < .05, the slope negative in at least 4 of 6 years (each year's own regression), and the decay gate (2019 + 2020 slopes summing < 0).

**Reported (not gates):**
- **The trade:** enter at the close when |z| ≥ 1.5, against the stretch; exit when z crosses 0 or after 40 FX days; one position at a time; net of the assumed costs. Reported: trades, net pips, win rate, worst trade, by year.
- **Dose:** the mean F20 by |z| bucket (1-1.5, 1.5-2, ≥ 2).
- **Placebo:** the same number of random-day entries, 1,000 draws.

**Power:** about 1,500 days but strongly overlapping (effectively about 75 independent 20-day periods). A slope of about −0.1 sd per unit z has power about 0.6. Stated as modest.

## Interpretation (stated now)

- **Pass:** neighbour crosses are a slow relative-value swing trade that can survive costs. Next: V1 (2021-2023), then an engineering study (stops, real cross quotes).
- **Fail:** the "range-bound cross" belief does not hold for 2015-2020 at a 20-day horizon.

## No rescue

Windows (120 / 20 / 40), thresholds and costs are frozen.
