# PRE-REGISTRATION FXR-16: do currencies keep drifting for 1-4 weeks after BIG economic-data surprises? (all currencies)

Written 2026-11-29, after FXR-15 and before computing anything for this study. Novelty: earlier follow-through tests stopped at the same day / next day / +3 days and were mostly US-only (FXF-3/5/6/7, FXR-10); this one tests 5-20-day drift after big surprises in every major currency's data.

## Counterparty block (§37)
- Statistical: after a big surprise, does the currency keep moving in the surprise direction from the next day?
- Economic: big surprises shift the expected policy path; reserve managers, real-money funds and model-based investors re-position over days to weeks; analysts revise forecasts gradually (forecast revision momentum).
- Counterparty: slow repricers and faders of the first move.
- Prediction noise would not give: larger drift for larger surprises (|z| ≥ 2.5 vs 1.5-2.5), positive in both directions.
- Execution: next-day H.10 noon entry, 3 bp, stops on daily closes, carry included.

## Data (validated: Forex Factory archive dates/actuals/forecasts; FRED H.10; OECD rates)
Universe: Forex Factory high-impact, non-policy events (rate decisions, votes, statements, speeches, auctions excluded) of USD, EUR, GBP, JPY, AUD, NZD, CAD, CHF series with ≥ 60 releases having actual and forecast 2007-2025. z = (actual − forecast) / sd of the prior 24 surprises of the same series (causal, ≥ 12 required). Orientation: higher = stronger currency, inverted for series whose name contains Unemployment, Claimant, Jobless or Claims (CPI higher = stronger: hawkish, stated now).

## Rules (fixed)
- Event: |z| ≥ 1.5. Trade the currency vs USD in the surprise direction (USD events: EUR/USD against the dollar's direction).
- Entry at the H.10 noon rate of the first business day after the event date; one position per instrument (events while a position is open are skipped).
- Exit after H = 10 trading days (primary; 5 and 20 neighbours) or at a 3 × N20 stop on daily closes. R = net return (carry, 3 bp) / stop distance.
- Discovery 2007-2016; one-shot check 2017-2025 if discovery passes.

## Pass (discovery)
Mean R > 0 at H 10 with one-sided p < .05; H 5 and H 20 > 0; above the random-direction 95th percentile (300 draws, same entries); positive after both stronger and weaker surprises; |z| ≥ 2.5 at least as good as 1.5-2.5. Reported: per currency, by year, win rate, average win/loss, $ at $15 risk.
