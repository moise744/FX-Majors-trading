# PRE-REGISTRATION FXR-14: speculator positioning extremes (CFTC) → contrarian 4-week trades in 7 currencies and gold

Written 2026-11-29 after downloading and validating the CFTC legacy archive, before computing any signal or return.

## Data (validated today)
- CFTC legacy futures-only reports 1986-2025 (cftc.gov/files/dea/history, 10 official files), contracts by CFTC code: JPY 097741, EUR 099741 (from 1999; the ECU contract before is excluded), GBP 096742, CHF 092741, CAD 090741, AUD 232741, NZD 112741, gold 088691. Open interest equals the separately downloaded TFF files exactly for EUR/GBP/JPY over 807 overlapping weeks. Weekly from 1993 (biweekly before).
- Prices: FRED H.10 noon NY daily rates (7 currencies, 1990-2025; as in FXI-91); gold: validated Dukascopy minute corpus, daily close at 17:00 NY (2003-2025).
- Carry: OECD IRSTCI monthly short rates, month m−1 average known at the end of month m (FXI-91 rule); long gold pays the US rate.

## Counterparty block (§37)
- Statistical: after speculators' net position reaches a 3-year extreme, does the currency move against them over the next 4 weeks?
- Economic: crowded speculative positions must eventually be unwound; new buyers are exhausted (Tornell & Yuan 2012).
- Counterparty: the crowded speculators (leveraged funds, CTAs) who must sell into the reversal.
- Wrong side, visible beforehand: their net position / open interest at an extreme percentile.
- Prediction noise would not give: profit from both extremes (long and short), and more at the more extreme 5% / 95% tails.
- Execution: H.10 noon rate entries; 3 bp round trip FX, 5 bp gold; stops on daily closes.

## Rules (fixed)
- Net = (non-commercial long − short) / open interest, as of Tuesday. Percentile of this week's Net within the prior 156 weekly values (≥ 104 required).
- Usable 7 calendar days after the as-of date (covers holiday-delayed Monday releases): entry at that day's price (next available day).
- Percentile ≥ 0.90 → short the currency vs USD (short gold); ≤ 0.10 → long. One position per instrument at a time.
- Exit after 20 trading days or a stop at k × N20 (mean absolute daily change over the prior 20 days) on daily closes, k = 3 (k = 2 and 4 reported for neighbours).
- R per trade = net return / stop distance; costs and carry included.

## Tests
- Discovery: FX 1993-2005 (EUR from 2000), gold 2004-2014.
- **T1 (primary):** pooled mean R over all FX trades > 0, one-sided t-test (instrument-clustered caution), p < .05; same sign at k = 2 and 4; both extremes (long and short) mean R > 0; above the random-direction 95th percentile (1,000 draws) on the same entries.
- **T2:** gold alone, same bars. Holm over T1/T2.
- Survivors → one-shot check: FX 2006-2025, gold 2015-2025 (pass: mean R > 0, one-sided p < .05).
- Reported: per currency, per year, 5%/95% tails, win rate, average win/loss, $ at $15 risk.
