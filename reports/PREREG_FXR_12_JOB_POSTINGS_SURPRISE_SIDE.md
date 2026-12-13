# PRE-REGISTRATION FXR-12: do Indeed job postings (as known then) call the side of jobs-report surprises? (USD, CAD, AUD, GBP)

Written 2026-11-29, after building and validating the point-in-time vintages and before computing any signal or hit rate.

## Data (validated today)
- Indeed Job Postings Index (Hiring Lab, GitHub), seasonally adjusted, rebuilt as point-in-time vintages from 305 weekly first-parent commits per country (2021-02-04 → 2026-11-17; `scripts/fxr_12_build_indeed_vintages.py` → `data/indeed/vintages.parquet`). First-known = commit time. Each vintage ends about 5 days (max 19) before publication.
- Second-source check: ALFRED vintages of FRED IHLIDXUS on 2023-06-15, 2024-06-14 and 2025-06-13 equal the GitHub vintage of the same date exactly (201 days each, max |diff| 0.000); ALFRED has no 2021-2022 vintages.
- Revisions are large (latest minus first-published value: median 0.01-0.25, max 3-25 index points), so only vintages are used.
- Releases: Forex Factory archive (validated: dates and actual/forecast; times unusable, dates only), ending 2025-04-07: USD Non-Farm Employment Change, CAD Employment Change, AUD Employment Change, GBP Claimant Count Change (higher = weaker; inverted).

## Counterparty block (§37)
- Statistical: does the postings trend known before the release call the side of (actual − forecast)?
- Economic: job adverts lead hiring; the consensus is formed days before and anchors on past prints; weekly postings data are not a standard input for all forecasters.
- Counterparty: traders positioned on the consensus.
- Wrong side, visible beforehand: postings accelerating or decelerating while the consensus stays near the last print.
- Prediction noise would not give: a pooled hit rate above 50% in both periods, higher when |postings signal| is large.
- Execution: not here; any survivor gets its own FX-reaction gate and entry pre-registration.

## Signal (fixed, no fitting)
Vintage = the latest commit before 00:00 local time of the release date. In that vintage: c30 = log(mean of the last 30 days) − log(mean of the 30 days before). Reference = the mean of c30 over the prior 365 days (rolling, same vintage).
- **P1 (primary):** call = sign(c30 − reference): postings accelerating → the jobs number beats the forecast (GBP claimant count: fewer claimants than forecast).
- **P2 (secondary):** call = sign(c30).

## Periods and tests
Discovery = releases 2021-03 → 2022-12; one-shot check = 2023-01 → 2025-04 (only if discovery passes). Ties (actual = forecast) excluded.
T1: pooled hit rate over the 4 countries, one-sided binomial, Holm over P1/P2; pass p < .05 and the hit rate > 50% in at least 3 of 4 countries. Reported: per country, by |c30 − reference| half, by year. Economic bar ≈ 65% reported, not gated.
