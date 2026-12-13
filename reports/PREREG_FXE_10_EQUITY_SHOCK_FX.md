# PRE-REGISTRATION FXE-10: equity-futures shock (MNQ, 1 minute) → USDJPY / EURUSD over the next 15-30 minutes — 2026-11-12

Written before any FXE-10 number is computed. MNQ 1-minute bars from Databento only (`../MNQ-Futures-trading/reports/_intraday_cache/mnq_1m_24h.pkl`, part `old`, 2020-23 used); FX from Dukascopy 1-minute bid + spread. Discovery 2020-23 only.

## Novelty
FXF-18 tested only the Nasdaq opening move held to the close (null). Minute-level equity shocks leading FX, with the FX pair still unmoved, were never tested on these pairs. (On MNQ itself, FX and gold minute shocks did not lead MNQ: v22.513-521; this tests the other direction.)

## Counterparty block (§23 rule 3)
| Question | Answer |
|---|---|
| Statistical | After a large 1-minute MNQ move while the FX pair has barely moved, does the pair move in the risk direction over the next 15 or 30 minutes by more than costs? |
| Economic | Equity index futures are the fastest risk gauge; FX dealers may re-price risk-sensitive pairs a little later |
| Counterparty | **FX liquidity providers quoting a pair that has not yet absorbed the equity risk move** |
| What makes them wrong / vulnerable | A stale FX quote after a visible equity shock |
| Execution | Decision at the close of the shock minute; FX market order at the measured bid/ask; exits 15 (T1) or 30 (T2) minutes later; minimum round trip 1.0 / 1.2 pips |
| Prediction a noise pattern would not make | The follow-through is in the risk direction (USDJPY up and EURUSD up after an equity rise), and beats random minutes; the same-minute FX move after shocks (positive control) shows the expected sign |

## Definitions (fixed now)
- MNQ 1-minute log return r (consecutive minutes only; minutes with |r| > 2% dropped as roll/bad-tick protection).
- Shock: |r| above the threshold of the day = the median over the previous 20 days of each day's 99.5th percentile of |r| (causal).
- FX "unmoved": the target's 1-minute return in the same minute has |return| ≤ the median absolute 1-minute return of the previous 20 days.
- Direction: risk-on (MNQ up) → buy USDJPY and buy EURUSD; risk-off → sell both.
- One open trade per pair per horizon; no trades 16:00-18:00 New York or on weekends.
- Placebo: 1,000 draws of the same number of random valid minutes with random directions.

## Tests
T1 / T2 per pair (4 tests, Holm): mean net pips > 0 (one-sided p < .05 on day-level sums), positive in both halves (2020-21, 2022-23), above the placebo 95th. Positive control reported: same-minute FX move in the risk direction after all shocks. Pass → V1 2024-25 and V2 2015-19 one shot each (V2 needs MNQ, which starts mid-2019, so V2 would be DATA-LIMITED), then the FXCM re-check.

## No rescue
No other threshold, filter, horizon or direction rule is tried if this fails.
