# PRE-REGISTRATION FXI-32: follow sharp moves that come with scheduled news — one-shot V1 (2021-2023) test (2026-11-21)

**Origin, disclosed (post hoc):** in FXI-31 (2015-2020, RESEARCH_RULES.md 6.84), sharp 30-minute moves with scheduled news continued over the next hour on all 5 instruments:
- EURUSD +0.92 bp;
- USDJPY +2.73;
- GBPUSD +2.37;
- AUDUSD +3.05;
- gold +8.69.

The same sign on every instrument, but it was not the pre-registered hypothesis, so it is tested here once on V1, untouched for the shock family. Written before any 2021+ price has been joined to a shock.

## Counterparty block (§17)

News shocks carry information; slower participants (real money, systematic models on longer bars) keep trading in the same direction after the first minutes. Counterparty: late faders. A noise pattern would not continue in the same direction on held-out years.

## Rules (frozen; the FXI-31 construction)

- **Shock:** at :00/:15/:30/:45, |r30| ≥ 3 × the causal sd of r30 at the same New York slot over the previous 60 FX days (warm-up from late-2020 prices, as a baseline only); declustered (no other shock in the previous 2 h).
- **News shock:** a scheduled item (high-importance US calendar, FOMC decision, Fed Chair/VC/Governor speech) in [t − 45 min, t].
- **Outcome:** R = sign(r30) × (log mid(t + 61) − log mid(t + 1)).
- **Trade:** follow at t + 1 (buy at the ask after an up-shock, sell at the bid after a down-shock), exit at t + 61 at the opposite side, minus $7/lot commission (bp as FXI-31; gold $0.07/oz).
- **Instruments:** EURUSD, USDJPY, GBPUSD, AUDUSD, XAUUSD (Dukascopy); FXCM second source for the 4 FX pairs.

## Test (one-sided)

- **Per instrument:** mean R of news shocks > 0. Holm across 5.
- **Pass (family):**
  - at least 3 of 5 instruments with Holm p < .05;
  - **and** the pooled follow-trade net > 0;
  - **and** a positive mean R in at least 2 of 3 years pooled across instruments.

**Reported:**
- the same excluding FOMC-decision shocks (FOMC first-move continuation already flipped in V1, FXI-15);
- no-news shocks for reference;
- per instrument and year.

**Power (stated now):** about 70 news shocks per instrument in 3 years.
- Gold: at its discovery mean (8.7 bp) against an sd of about 30 bp, power about 0.9.
- FX pairs: at 1-3 bp against an sd of about 12 bp, power about 0.2-0.6.
- The family rule therefore probably needs gold plus two FX pairs.

## Interpretation (stated now)

- **Pass:** news-driven spikes carry tradable momentum for an hour (a retail-speed edge). Next: FXCM, V2, an engineering study (spreads during news, slippage) and the forward record.
- **Fail:** REJECTED (V1); the 2015-2020 continuation was period-specific.

## No rescue

V1 is spent for the shock family after this run.
