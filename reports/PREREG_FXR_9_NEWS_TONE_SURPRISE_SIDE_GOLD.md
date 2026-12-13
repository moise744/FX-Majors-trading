# PRE-REGISTRATION FXR-9: does the accumulated US news mood call the side of the big US release surprises? (with gold)

Written 2026-11-29, after FXI-37 (row 6.176) and before any FXR-9 number. Owner: accumulate news day by day to form the anticipation; include gold.

## Counterparty block (§37)
- Statistical: does sign(US news-tone z, accumulated since the previous release up to the day before) match sign(actual − consensus)?
- Economic: the consensus is collected days before and anchors on past data; a broad change in the news mood (layoffs, strikes, storms, spending stories) may lead the data.
- Counterparty: traders positioned on the consensus.
- Wrong side, visible beforehand: a strongly positive or negative accumulated news mood while the consensus stays near the last print.
- Prediction noise would not give: a higher hit rate in the top tercile of |tone z|.
- Execution: not here.

## Data (validated row 6.176)
GDELT 15-minute aggregates, region US: event-weighted tone and Goldstein scale; first_known per file. Calendar consensus/actual (validated). Releases: NFP, CPI m/m, Retail Sales m/m. Discovery 2015-2020; one-shot 2021-2024 (calendar only) for a pass.

## Signal (fixed)
For each release at time t: N = US tone over all files with first_known in [previous release of the same series, 00:00 NY of the release day), event-weighted. Reference = the same quantity over the prior 90 days of daily US tone (mean and sd of daily tone). z = (N − mean) / sd. Call = sign(z): better mood → "stronger" outcome (actual > consensus) for all three (CPI: stronger economy → hotter inflation, stated now).
Secondary: the same with the Goldstein scale (cooperation vs conflict).

## Tests
- T1 primary: pooled over the 3 releases, hit rate over calls with actual ≠ consensus, one-sided binomial p < .05, and > 50% in each release. Secondary (Goldstein) reported; Holm over 2.
- Reported: per release, by |z| tercile, by year. Economic bar 65% stated, not gated.
- **Gold part (descriptive scale, 2015-2020 prices):** for each release, the move 08:29 → 08:45 NY in the "stronger-US" direction (USDJPY +, EURUSD −, XAUUSD −), Spearman with the surprise, mean move in the surprise direction and mean round-trip cost (spread + 0.70 bp for FX; spread + $0.07 for gold, in bp).
