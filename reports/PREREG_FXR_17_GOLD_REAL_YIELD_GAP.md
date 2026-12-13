# PRE-REGISTRATION FXR-17: when gold strays far from what US real yields imply, does it come back?

Written 2026-11-29 after validating the real-yield data and before computing any signal. Novelty: no gold / real-yield study exists in the ledgers.

## Data
- US 10-year real yield: FRED DFII10 2003-2026, identical to the US Treasury's daily real yield curve on 1,002/1,002 checked days (2008, 2013, 2020, 2023). Market data, not revised. Used with a one-day lag (published after the close).
- Gold: validated Dukascopy corpus, daily close (last bar before 17:00 NY). US short rate (OECD, FXI-91 rule) for the cost of holding gold.

## Counterparty block (§37)
- Statistical: when gold's price is far above (below) the level its rolling relationship with real yields implies, does gold fall (rise) over the next 4 weeks?
- Economic: gold earns no interest, so its opportunity cost is the real yield (Erb & Harvey 2013); temporary flows (ETF buying, momentum, central-bank purchases) push it away from that anchor and later fade.
- Counterparty: momentum and flow-driven buyers/sellers who pushed gold away from fair value.
- Prediction noise would not give: profit on both sides (rich → short, cheap → long), more at larger gaps.
- Known risk, stated now: the gold/real-yield link broke from 2022 (gold rose with real yields); the check period contains that.
- Execution: entry at the gold daily close, 5 bp round trip, stops on daily closes.

## Rules (fixed)
- Each day t: OLS of log(gold) on DFII10 over the prior 250 trading days, using data up to t−1 (both series). Gap z = residual at t−1 / sd of the 250 residuals.
- z ≥ +1.5 → short gold; z ≤ −1.5 → long. Entry at the close of day t. One position at a time.
- Exit after 20 trading days or at a stop of 3 × N20 (mean absolute daily change, prior 20 days) on daily closes. Long gold pays the US short rate (short earns it). R = net return / stop distance.
- Discovery 2004-2014; one-shot check 2015-2025 if discovery passes.

## Pass (discovery)
Mean R > 0, one-sided p < .05; both sides > 0; thresholds 1.0 and 2.0 and holds 10 and 40 days all > 0; above the random-direction 95th percentile (300 draws). Reported: win rate, average win/loss, by year, $ at $15 risk, the rolling slope (to show the relationship's sign over time).
