# PRE-REGISTRATION FXI-31: do sharp 30-minute moves without scheduled news reverse, while news-driven moves continue? (2015-2020 discovery) (2026-11-21)

Written before any shock outcome has been computed. Motivation: FXI-30 (reversal pays more after turbulent periods; the liquidity-provision premium) and lesson R22 (prefer high-count questions). Literature clue: Chan (2003), "stocks with no-news price jumps reverse; news jumps drift". Not tested in this repository (earlier streak fades, v1 FX_H49, did not separate news from non-news). New family. V1/V2 untouched. Decay gate applies. Opposite-condition control built in.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Statistical | After a sharp 30-minute move, does price reverse over the next hour when there was no scheduled news, and not when there was? |
| Economic | No-news shocks are mostly liquidity events (large orders, stop cascades); dealers absorb them and are paid when price returns. News shocks carry information and persist |
| Counterparty | The impatient trader or stop orders driving the no-news shock |
| What makes them wrong | Paying for immediacy in thin conditions |
| Execution | Entry 1 minute after detection at the ask/bid; exit 60 minutes later; costs = the real spread + $7/lot commission |
| Prediction a noise pattern would not make | No-news reversal < news-shock follow-through (the contrast) |

## Data and definitions (frozen)

- **Instruments:** EURUSD, USDJPY, GBPUSD, AUDUSD (Dukascopy; FXCM second source) and XAUUSD; `detector.prepare` validity; 2015-2020 only (asserted).
- **30-minute return at minute t:** r30_t = log mid(t) − log mid(t − 30). Evaluated every 15 minutes (on :00, :15, :30, :45).
- **Shock:** |r30_t| ≥ 3 × the causal standard deviation of r30 at the same New York 15-minute slot over the previous 60 FX days.
  - **Declustering:** no other shock of the same instrument in the previous 2 hours.
- **News shock:** a scheduled item (high-importance US calendar item, FOMC decision, or a Fed Chair/Vice Chair/Governor speech, from the owned schedules) with time in [t − 45 min, t].
  - **No-news shock:** none.
  - Disclosed limit: unscheduled news and non-US scheduled data are not in the schedule, so some "no-news" shocks are mislabelled. This biases the contrast toward 0, i.e. it is conservative.
- **Outcome:** R = sign(r30_t) × (log mid(t + 61) − log mid(t + 1)). Negative = reversal.
- **Trade (no-news shocks):** fade at t + 1 (sell at the bid after an up-shock, buy at the ask after a down-shock), exit at t + 61 at the opposite side, minus a commission of $7/lot round trip converted to bp (EURUSD/GBPUSD/AUDUSD about 0.6-0.9 bp, USDJPY about 0.7 bp, gold $0.07/oz).

## Tests (per instrument, one-sided; Holm across all 10)

- **T1:** mean R of no-news shocks < 0.
- **T2:** mean R(no-news) < mean R(news) (Welch).

**Instrument pass:** both Holm p < .05, no-news R < 0 in at least 4 of 6 years, and the decay gate (the 2019 + 2020 sum < 0).

**Family claim:** at least 3 of 5 instruments pass.

**Reported:** shock counts, the trade net (bp and pips) by year, and a dose check (|z| 3-4 vs ≥ 4).

**Power:** shock counts are stated after the count step (counts only); at several hundred per instrument, R of −2 bp against an sd of about 15 bp gives power above 0.9.

## Interpretation (stated now)

- **Family passes:** an intraday liquidity-provision edge (fade no-news shocks). Next: FXCM, then V1, then an engineering study (execution speed, spreads during shocks).
- **Fails:** shocks do not reliably reverse after costs, with or without news.

## No rescue

Thresholds (3 sd, 30 min, 60 min, 2 h declustering, a 45-minute news window) and tests are frozen.
