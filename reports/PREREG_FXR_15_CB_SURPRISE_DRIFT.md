# PRE-REGISTRATION FXR-15: do currencies keep drifting for days after a central-bank rate surprise?

Written 2026-11-29 after validating the decision data (below) and before loading any price for this study.

## Data (validated today)
- Decisions, forecasts and actual rates: Forex Factory archive (dates validated earlier). Rate values: Fed upper target = FRED DFEDTARU 60/60; ECB MRO = FRED ECBMRRFR 156/156 after 2008-10 (FRED's series has only 6 changes before the fixed-rate tenders of Oct 2008; the archive's 2007 values fit the true minimum-bid path); RBA and RBNZ: every rate change in the archive matches a BIS change of the same size within 8 days (24/24, 26/26).
- Surprises (actual ≠ forecast) 2007-2025: AUD 24, NZD 15, CAD 13, EUR 9, GBP 7, CHF (SNB) 5, JPY 5, USD 3 = 81.
- Prices: FRED H.10 noon NY daily; carry from OECD short rates (FXI-91 rule).

## Counterparty block (§37)
- Statistical: after a hawkish (dovish) surprise, does the currency keep rising (falling) from the next day over 1-4 weeks?
- Economic: a policy surprise changes the expected rate path; slow-moving investors (reserve managers, real-money funds) rebalance over days, and the surprise signals more moves to come (policy inertia).
- Counterparty: investors who faded the move or are slow to reprice.
- Prediction noise would not give: drift larger for larger surprises (|actual − forecast| ≥ 0.5 pt vs 0.25), the same sign in both periods.
- Execution: entry at the next day's H.10 noon rate (after every bank's announcement), 3 bp round trip, stops on daily closes.

## Rules (fixed)
- Direction: actual > forecast → long the currency vs USD; actual < forecast → short. For Fed surprises the trade is in EUR/USD against the dollar's direction (hawkish Fed → short EUR).
- Entry at the H.10 noon rate of the first business day after the decision date. Exit after H = 10 trading days (primary; 5 and 20 reported as neighbours) or at a stop of 3 × N20 on daily closes.
- R = net return (incl. carry, 3 bp) / stop distance.
- Discovery: decisions 2007-2016; one-shot check 2017-2025 if discovery passes.

## Pass (discovery)
Mean R > 0 at H 10, one-sided p < .05; H 5 and H 20 also > 0; above the random-direction 95th percentile (1,000 draws, same entries); both directions (hawkish and dovish) > 0. Reported: the decision-day close-to-close move in the surprise direction (to confirm the surprise sign is priced), dose by surprise size, per bank, by year, $ at $15 risk.
