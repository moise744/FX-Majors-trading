# PREREG FXR-26: the first-passage probability engine (owner 2026-12-12)

Written before any result. Owner: "we don't need to predict where price will be; we need to know, if I enter at this
price, how much chance it continues in my favour versus against me ... use advanced mathematics ... all instruments ...
one idea, adjusted per instrument".

## The mathematics
- For a driftless martingale price, the probability of touching +a before -b is b/(a+b) (optional stopping theorem):
  0.50 for a 1:1 bracket, 0.333 for a 1:2 bracket. An edge exists only where the conditional probability, given what is
  known at the entry, differs from this baseline by more than costs require: for a 1:1 bracket, p > 0.5 + c/(2a)
  (c = round-trip cost, a = barrier distance).
- So the engine estimates P(up barrier first | state at entry) and trades only where that estimate, made on data the
  model never saw, clears the cost-adjusted break-even.

## Instruments and data (one engine, fitted per instrument)
- MNQ (Databento RTH 1-minute; train 2020-21, test 2022; one-shot check 2023-25), gold, silver, EUR/USD, USD/JPY,
  GBP/USD, AUD/USD (Dukascopy bid + half spread; train 2015-18, test 2019-20; one-shot check 2021-23).
- Bars: 15 minutes. Entries sampled every 4th bar (hourly) to limit overlap; entry at the next bar open.

## Labels
- Barriers ±1.0 × ATR14 (15-minute) from the entry price (primary, 1:1); secondary 1:2 (stop 1 ATR, target 2 ATR).
- Time limit 32 bars (8 hours) for FX/metals; MNQ the session's last bar. y = 1 if the upper barrier is touched first,
  0 if the lower; a bar touching both is ambiguous and dropped from the probability label (kept in the trade simulation
  as a stop, worst case). Time-outs are excluded from the label, closed at the limit in the trade simulation.

## State at entry (causal, scale-free, declared now; the same 12 for every instrument)
Returns over the last 1, 4, 16 and 64 bars in ATR units; position within the session's range so far; distance from
EMA50 in ATR; ATR14 / ATR200 (volatility regime); RSI14; signed streak of same-direction closes; distance to the prior
day's high and low in ATR; hour of day (sin, cos).

## Models
Logistic regression (standardised features) and LightGBM (fixed: 200 trees, depth 3, learning rate 0.05, min 200
samples per leaf; no tuning). Trained on the train years only, with a one-day purge gap before the test years.

## Trade rule and metrics (test years)
- Long when p̂ ≥ 0.5 + m, short when p̂ ≤ 0.5 − m, with m = cost-break-even margin + 0.02, computed per trade
  (m_i = c_i / (2 × ATR_i) + 0.02). 1:1 bracket, exits as labelled; result in R net of costs.
- Reported per instrument and model: test AUC, calibration (deciles of p̂ vs realised up-first rate), the unconditional
  up-first rate, number of trades, net R per trade, by test year, and the random-direction 95th percentile on the same
  entries.

## Pass rule (discovery test years)
A cell (instrument × model) passes if test AUC > 0.52, net R per trade > 0 with one-sided p < .05 after BH across the
14 cells (q < .10), positive in both test years, and above the random 95th percentile. Passing cells get ONE check on the
check years with nothing changed (Holm). The 1:2 bracket is reported as secondary.

## Counterparty block (§37)
- Statistical: is P(up first | state) different from the martingale baseline after costs, out of sample?
- Economic: price paths would carry state-dependent drift if some participants trade predictably on those states
  (trend-followers adding to momentum, mean-reversion liquidity providers fading stretches, session flows).
- Counterparty: whoever trades against the predicted direction for non-informational reasons (hedgers, liquidity
  providers, stop-outs).
- What makes them wrong: persistent drift conditional on the state that they do not price.
- Decision-time evidence: only the 12 causal features at the bar close.
- Prediction a noise pattern would not make: calibrated probabilities on unseen years (deciles line up with outcomes)
  and the same feature directions across instruments.
- Execution: market entry at the next 15-minute bar open; real spreads (FX/metals) and 1.5 pt (MNQ).
- Prior evidence: next-bar direction ML on OHLCV was AUC 0.50-0.51 on MNQ (v19, ML3-4, v23.98) and FX patterns were null;
  this differs by using barrier (first-passage) labels scaled to volatility across 8 instruments with a calibration test.
