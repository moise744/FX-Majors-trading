# PRE-REGISTRATION FXE-1: crowded yen-carry positioning x risk shock -> USDJPY unwind (2026-11-09)

Written before any FXE-1 number is computed. RESEARCH_RULES.md v5.0 §23 (counterparty block required). Novelty: positioning alone was tested (Phase 5 USDJPY G/H; FX_H27/H38), and VIX alone was tested (Phase 5 USDJPY C: VIX up -> USDJPY up on average, the opposite of the safe-haven story). Their **interaction** has not been tested.

## Counterparty block (§23 rule 3)
| Question | Answer written before the test |
|---|---|
| Statistical | After a large one-day rise in VIX, does USDJPY fall more over the next 1-3 days when speculators are crowded into the yen-carry trade (short yen) than when they are not? |
| Economic | Carry trades earn interest slowly and lose quickly. A volatility shock raises value-at-risk and margin, so leveraged carry holders must cut positions together (Brunnermeier, Nagel and Pedersen 2008, "carry trades and currency crashes"). Their forced buying of yen pushes USDJPY down for several sessions, not just at the shock |
| Counterparty | **Leveraged funds holding short-yen futures** (CFTC TFF "leveraged money"), and the cash-market carry holders they proxy. Constraint: risk limits and margin calls, not a view on the yen. Where they need liquidity: they must buy yen after the shock, at whatever price |
| What makes them wrong / vulnerable | A risk shock while the position is crowded. Observable at decision time: the VIX close (16:15 ET) and the latest *published* COT report (Friday 15:30 ET) |
| Execution | Enter at 17:15 New York on the shock day (after the VIX close; outside the 16:55-17:10 rollover window); short USDJPY at the bid, exit at the ask; holds of 1 or 3 sessions pay the swap (the carry the unwinders were earning) |
| Testable prediction a noise pattern would not make | The yen-buying should appear **only when crowding is high**. On uncrowded shock days the prior evidence (USD as the dash-for-cash currency) predicts USDJPY flat or up. The mirror (a large VIX **fall** while crowded) should not produce yen buying |

## Definitions (fixed now)
- **Data:** Dukascopy USDJPY 1-minute bid + spread (`downloader/data/processed`), CBOE VIX daily close (`../MNQ-Futures-trading/data/cboe/VIX_History.csv`), CFTC TFF yen futures leveraged money (`../MNQ-Futures-trading/data/cftc_cot/usdjpy_tff_weekly.csv`), BIS policy rates for the swap.
- **Decision days:** US business days with a VIX close; the decision is at 16:15 ET (VIX first-known).
- **Shock:** the VIX log change (day d-1 -> d) is above the causal 80th percentile of the previous 250 VIX log changes (strictly earlier days).
- **Crowding:** C = -(leveraged net) / open interest (positive = short yen = long USDJPY carry), from the latest report with first-known (`engine.pit.cot_first_known`) before the decision. Crowded = C at or above the causal 2/3 quantile of the previous 156 reports.
- **Trade:** short USDJPY at 17:15 NY on day d at the bid; exit at the ask at 16:50 NY, **H1** = next business day, **H3** = third business day, capped at Friday 16:30 NY (no weekend holds). Cost: the measured spreads plus enough to reach at least the §16 round trip of 1.2 pips. Swap: (dirn x (r_JPY - r_USD) - 1%) per year per night, triple on the night into Thursday. Results in pips, reported with and without swap.

## Tests
- **Discovery: 2020-01 to 2023-12 only.** 2024-25 (V1), 2015-19 (V2) and 2026 (V3) are not computed.
- **T1 (primary, H1), T2 (H3):** D = mean net (crowded shock) - mean net (uncrowded shock) > 0; Welch one-sided p, Holm over {T1, T2}.
- **Pass (each horizon):** Holm p < .05; AND crowded-shock mean net > 0 in both halves (2020-21, 2022-23); AND crowded-shock mean above the 95th percentile of 1,000 random draws of the same number of crowded **non-shock** days.
- **Falsification (reported, both must hold for a pass):** (F1) uncrowded-shock short mean net ≤ 0; (F2) crowded days with a VIX **fall** below the causal 20th percentile give short mean net ≤ the crowded-shock mean.
- Descriptive only: by year, crowding terciles (dose-response), with and without swap.
- **Power, disclosed in advance:** about 1,000 decision days, about 200 shocks, about 65 crowded shocks. Only a large effect can pass; a fail is UNDERPOWERED, not proof of absence.

## If discovery passes
Freeze, then one shot on V2 (2015-19), then one shot on V1 (2024-25). Disclosure: V1 contains the August 2024 carry unwind, a famous episode known before this test; a V1 pass therefore counts as weaker evidence than V2. Then the second-source re-check (§23 rule 2).

## No rescue
No other shock definition, crowding window, horizon or asset-manager variant is tried if this fails. Those would be new pre-registrations with their own reasons.
