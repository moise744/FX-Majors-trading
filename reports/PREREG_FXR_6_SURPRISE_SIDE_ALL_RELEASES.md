# PRE-REGISTRATION FXR-6: can we tell in advance whether a US release will beat or miss the consensus? (all releases)

Written 2026-11-29, after FXR-5 (row 6.172) and before any FXR-6 number. Owner: the anticipation only needs to say "good" or "bad" vs expectations; we enter early, wait for the news. This study tests the anticipation alone (no prices). Entries (as early as a day before, dynamic entries such as on a quiet sideways range) come only for releases whose anticipation survives.

## Counterparty block (§37)
- Statistical: is sign(anticipation) = sign(actual − consensus) more often than chance, per release?
- Economic: forecasters anchor on past values and adjust slowly to new information (Campbell & Sharpe 2009, "Anchoring bias in consensus forecasts"; economic surprise indices are persistent).
- Counterparty: traders positioned on the consensus.
- What makes them wrong: an anchored or stale consensus. Visible beforehand: consensus far from the last print; a run of same-sign surprises across other releases.
- Prediction pure noise would not give: hit rates above 50% repeatedly across many releases, and stronger when the anchoring gap is larger.
- Execution: not tested here.

## Data
Validated investing.com calendar (rows 6.167, 6.170), US releases 2015-2024. Universe = every US series with ≥ 100 consensus values, excluding energy/oil inventories, rig counts and the Fed rate decision (not macro surprises in this sense). Discovery 2015-2020; one-shot check 2021-2024 for survivors only.

## Signals (fixed, no fitting)
- **S1 anchoring:** sign(consensus − previous print of the same series). Tie → no call.
- **S2 surprise momentum:** mean of the standardised surprises (actual − consensus, divided by the sd of that series' prior 24 surprises, causal) of all OTHER series released in the 30 days before this release (first-known ≤ release − 5 min), each oriented "stronger economy = +" (inverted: initial claims, continuing claims, unemployment rate). Call = its sign, with the target release oriented the same way. Requires ≥ 5 surprises in the window.

## Test
Per release × signal: hit rate over calls with actual ≠ consensus; one-sided binomial p. BH over all release × signal cells. Discovery survivor: hit > 50%, BH q < .10, ≥ 20 calls.
Also reported: the pooled hit rate per signal (all releases; release-clustered caution), and, for S1, the hit rate in the top vs bottom half of |consensus − previous| / sd.
Survivors → one-shot 2021-2024 (calendar only), pass: hit > 50%, one-sided p < .05, Holm across survivors. Only then a separate pre-registration for early/dynamic entries on V1 prices.

## AMENDMENT 1 (2026-11-29, after the discovery output, before any 2021-2024 number)
Discovery survivors: Business Inventories (MoM) S1 and Housing Starts S1 (frozen; one-shot check as written). Added, descriptive only (cannot create a survivor): the pooled S1 and S2 hit rates over all 47 series in 2021-2024, and the number of series above 50%. Disclosed: the pre-stated dose prediction for S1 (larger anchoring gap → higher hit) failed in discovery (54.4% vs 54.2%).
