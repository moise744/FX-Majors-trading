# PRE-REGISTRATION FXENG-1: can the post-speech volatility be traded? A breakout bracket after Fed policy speeches (2026-11-20)

**Engineering study, not validation.** It uses only periods already spent for the FXI-7 family (2015-2025: discovery, V1, V2). Its result can say "this use does or does not pay after costs on history". It is not new evidence that the effect exists. RESEARCH_RULES.md §19 (from research to a trading framework). Written before any trade simulation has been run.

## Question

FXI-7 (SUPPORTED on V1 and V2, FXCM-reproduced) shows about +9% to +22% extra USD range in the hour after a policy-relevant Fed speech by a Vice Chair or Governor, with no direction. A volatility effect without direction can pay only through a trade that profits from a move in either direction **and** continuation after the move starts. The common retail form is a breakout bracket: a buy-stop above and a sell-stop below. This study asks whether that pays after spread and slippage, and whether it pays more after speeches than at matched quiet times.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Statistical | Is the bracket's net P&L after speeches > 0, and > the same bracket at matched controls? |
| Economic | Re-pricing after a speech may continue for minutes once it starts (slow digestion), which a breakout captures |
| Counterparty | Liquidity providers quoting through the move; traders fading the first move |
| What makes them wrong | Persistent re-pricing in one direction during the hour |
| Execution | Stop orders fill at or after the level (slippage); 1-minute bars cannot show the order within a minute, so the worst case is assumed |
| Prediction a noise pattern would not make | Speech brackets beat control brackets; a volatility increase with no continuation would raise both wins and losses and leave the net about −costs |

## Rule (frozen)

- **Events:** the policy-relevant speeches (P ≥ 10) that survive the FXI-7b exclusion in each period's own construction: the owned calendar for 2015-2024, the reconstructed schedule for 2025. Same speaker set as FXI-7. Text is published at t, so scoring is possible by t + 1 min.
- **Pairs:** EURUSD and USDJPY, the two most liquid, each traded separately. Dukascopy bid OHLC + spread; ask = bid + spread.
- **At t + 1 min:**
  - reference mid m₀ = the mid close of minute t + 1;
  - d = k × E, where E is the causal expected 60-minute mid range for that 15-minute slot (`burstvol.causal_slot_median`), k ∈ {0.5, 1.0};
  - a buy-stop at m₀ + d (fills when the ask high reaches it) and a sell-stop at m₀ − d (fills when the bid low reaches it);
  - the first to fill is the trade; the other is cancelled;
  - if both are touched in the same minute, **no trade**.
- **After entry:**
  - stop-loss at the entry ∓ d (a loss of d plus costs);
  - time exit at t + 61 min at the bid close (long) or ask close (short);
  - no target.
  - If the stop and the entry fall in the same minute, the stop is assumed hit.
  - If entry and stop can both be touched in one later minute, the stop is taken.
- **Costs:**
  - the actual spread is paid through bid/ask fills;
  - slippage 0.2 pip on each stop-order fill (entry and stop-loss);
  - no commission (spread-only broker assumption; a 0.6-pip round-trip commission sensitivity is reported).
- **Controls:** the same bracket at the FXI-7-family control times (same weekday and minute, ±8 weeks, same exclusion), up to 6 per speech.

## Tests (Holm across the 4 cells: 2 pairs × 2 k)

- **E1:** mean net P&L per speech bracket > 0 (in pips, one-sided t-test, triggered trades only, also reported per speech including no-trade).
- **E2:** speech mean net − control mean net > 0 (Welch, one-sided).

**Useful (pass):** both E1 and E2, Holm p < .05, in the same cell, **and** positive in at least 2 of the 3 periods (2015-2020, 2021-2023, 2024-2025).

Reported:
- trigger rate;
- win rate;
- average win and loss;
- worst trade;
- the share of trades stopped;
- net per year;
- the commission sensitivity;
- a stop-hit risk table for a position already open at t: P(a stop k × E away is hit within the hour), speech vs control (the practical "do not hold a tight stop through a Fed speech" fact).

## Interpretation (stated now)

- **Pass:** a bracket after policy speeches pays on history after costs; next is a forward paper record before any money.
- **E2 passes but E1 fails:** speeches make brackets less bad than usual but not profitable. The effect is a risk/timing fact only.
- **Both fail:** volatility without continuation; the effect is useful only for risk management (stop placement, sizing), not as a trade.

## No rescue

k, timing, exits, costs and pairs are fixed. Other forms (straddles, other pairs, targets) are new IDs.
