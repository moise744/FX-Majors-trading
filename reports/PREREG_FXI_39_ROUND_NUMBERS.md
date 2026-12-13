# PRE-REGISTRATION FXI-39: do round-number levels make price bounce (take-profit orders) and speed up after a break (stop-loss orders)? (2015-2020 discovery) (2026-11-21)

Written before any level statistic has been computed. Not tested before in this repository (search: "round number", "Osler", "big figure" → nothing). Literature: Osler (2000, 2003, "Currency orders and exchange-rate dynamics", Journal of Finance), from a bank's real order book: take-profit orders cluster **at** round numbers and stop-losses **just beyond** them. New family. V1/V2 untouched; the decay gate applies.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Economic | Retail and corporate take-profit orders sit at round levels, giving liquidity against the approaching move (a bounce). Stop-losses sit just beyond, so a break triggers forced orders (acceleration) |
| Counterparty | Traders whose resting orders sit at obvious levels |
| What makes them wrong | Predictable order placement |
| Prediction a noise pattern would not make | **Round levels** behave differently from **placebo levels** built the identical way at non-round offsets |

## Data and definitions (frozen)

**Instruments:** EURUSD, GBPUSD, AUDUSD, USDCAD, USDJPY and XAUUSD. Dukascopy 1-minute bars, `detector.prepare` validity, 2015-2020 (asserted). Mid high/low = bid high/low + spread / 2.

**Grid g:**
- 0.0100 for the non-JPY pairs (big figures, 100 pips);
- 1.00 for USDJPY;
- $10 for gold.

**Level sets:**
- **Round** = k·g.
- **Placebo** = k·g + 0.31g and k·g + 0.69g (pooled).
- Half-figures are deliberately excluded from the placebo.

**Touch event at level L, minute t (approach from below):**
- the prior 60 minutes' maximum mid high < L ≤ the mid high at t;
- the prior 60 minutes' minimum mid close ≤ L − 0.1g;
- mirror rules for an approach from above;
- the nearest level is used if several qualify;
- declustering: one event per instrument and level per 24 h.

**Outcome:** R30 = s × (mid close at t + 30 − L) / L × 10⁴ bp, with s = +1 when approaching from below (positive = continuation through the level).

**Break event (H2):** among touch events, the first minute within 10 minutes of t whose close is ≥ 0.05g beyond L in the approach direction. Outcome C30 = s × (mid at break + 30 − mid at the break minute's close), in bp.

## Tests (per instrument, one-sided Welch; Holm across all 12)

- **H1 bounce:** mean R30 at round levels < at placebo levels.
- **H2 acceleration:** mean C30 at round levels > at placebo levels.

**Instrument pass (per hypothesis):**
- Holm p < .05;
- the round − placebo difference has the predicted sign in at least 4 of 6 years;
- the decay gate (2019 + 2020 in the predicted direction).

**Family claim per hypothesis:** at least 3 of 6 instruments pass.

**Reported:**
- event counts;
- a fade trade at round touches: market entry at the touch-minute close against the approach, exit at +30, costs = the measured spread + $7 commission (gold $0.07/oz);
- a follow trade after round breaks, with the same costs;
- per year.

**Power:** about 1-3 round touches a week per instrument, i.e. about 300-900 in 6 years, and about 2× that for the placebo. A 3 bp difference against an sd of about 20 bp gives power of about 0.6-0.9.

## No rescue

Grids, offsets, the 60-minute approach, 0.1g, 0.05g, 10 and 30 minutes, and the 24 h declustering are frozen.
