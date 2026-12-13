# PRE-REGISTRATION FXR-22: does a pre-trained time-series foundation model (Amazon Chronos-Bolt) forecast gold / FX direction?

Written 2026-12-10, before running the model on any market data. Owner question: can advanced machine learning (large pre-trained models) find what our methods missed?

## Why this design avoids the usual ML trap
The model is used **zero-shot**: its weights were trained by Amazon on many public time series and are **not fitted to our data at all**, so there is no in-sample overfitting to our history. Model: `amazon/chronos-bolt-small` (open weights, CPU), package `chronos-forecasting==2.2.2`. Secondary: `amazon/chronos-bolt-base`.

## Data
Validated daily closes (last minute bar before 17:00 New York, FX-day convention, as FXR-19/20): discovery 2006-2014 on XAUUSD, EURUSD, USDJPY, XAGUSD. One-shot check 2015-2025 on the same four plus GBPUSD, AUDUSD, USDCAD, USDCHF, NZDUSD.

## Signal (fixed)
On each day t: input the last 256 daily closes up to and including t; take the model's **median** forecast for t+1 (H1) and t+5 (H5). Signal = sign(median forecast − close_t). No tuning of any kind.

## Trades
- H1: position from close t to close t+1, every day (daily rebalance; cost charged only when the side changes).
- H5: position from close t held 5 days, non-overlapping.
- Round-trip costs: FX 1.5 bp, gold and silver 4 bp (daily-close execution; conservative vs observed spreads).

## Baselines (must be beaten)
Momentum: sign(20-day return); always long; random direction (1,000 draws).

## Counterparty block (§37)
- Statistical: does the model's direction call earn more than chance and simple momentum?
- Economic: a model trained on many series may capture generic structure (trend, mean reversion, volatility patterns) that persists in prices.
- Counterparty: none specific: a pure pattern hypothesis; the efficient-market prior says gold/FX daily returns are close to unpredictable.
- Prediction noise would not give: positive in most instruments and both periods, above momentum and random.

## Pass (discovery, H1 primary)
Pooled mean daily net return > 0 with Newey-West one-sided p < .05; above the random-direction 95th percentile; above the momentum baseline; positive in at least 3 of 4 instruments. H5 and the base model reported as secondary (Holm over H1/H5). A pass goes to the one-shot 2015-2025 check on 9 instruments (pass: pooled p < .05, positive in at least 6 of 9).
Reported: directional hit rate, per instrument, per year.

## Note after discovery (before the check)
Discovery passed the pre-registered rules (H1 +928 bp/yr, p .024; momentum +908; random 95th +357; 4/4 instruments positive). Disclosed: the pre-registered always-long baseline was omitted by the script and computed afterwards from the saved rows: always-long +514 bp/yr; model − always-long +414 bp/yr (years −4,292 to +3,817 bp). The model's direction agrees with 20-day momentum on 57% of days; on disagreement days it earns +69 bp/yr-equivalent (hit 50.3%), so the edge is essentially momentum. The one-shot check runs unchanged (small model, offline: the base model download failed on a broken connection, so it is not part of the check).
