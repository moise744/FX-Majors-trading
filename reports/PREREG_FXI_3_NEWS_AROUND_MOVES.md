# PRE-REGISTRATION FXI-3: unscheduled news activity (GDELT) around big intraday swings (2026-11-18)

Written **before** the GDELT backfill is complete and before any GDELT number has been joined to a movement or control. The only GDELT output seen so far is the Brexit-night data-quality example (UK event counts, 23-24 June 2016), with no price data alongside it.

- **Cases:** the same S2 movements with matched controls as FXI-2 (`research/movements/catalogue.parquet`, `controls_v2.parquet`), 2015-2020.
- **Information:** `data/gdelt/agg_<year>.parquet` (15-minute aggregates per region; first_known = file time + 15 minutes).
- The code refuses to run until `data/gdelt/COMPLETE.json` exists.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Statistical | Do big swings coincide with, or follow, unusual bursts of news activity in the pair's economies more often than time-matched quiet windows do? |
| Economic | Unscheduled events (political shocks, conflict, policy surprises outside the calendar) change risk and rate expectations |
| Counterparty | Holders of positions that assume "no news", and liquidity providers re-quoting into the shock |
| What makes them wrong | A sudden, large flow of news about one of the two economies |
| Execution | Not tested: a description of what surrounds moves. GDELT's first-seen time can lag the event, so a "before" finding is the strict test; a "during" finding describes the cause but may not be early enough to trade |
| Prediction a noise pattern would not make | (a) More bursts in movement windows than in controls **matched on weekday, time of day, nearby date and volatility** (the daily news cycle is balanced). (b) Over **swings with no scheduled trigger** (FXI-2), the excess is larger. (c) Relative tone between the two economies points the way the pair moved |

## Definitions (frozen)

**Regions per currency:** USD → US; EUR → EA; JPY → JP; GBP → UK; CHF → CH; CAD → CA; AUD → AU and CN; NZD → NZ and CN (China counts for the commodity currencies).

**Causal baseline.** For each region and New York minute-of-day slot (15-minute buckets), the median of n_events over the **previous 28 days** at the same slot. Days with no file are skipped; the first 28 days of 2015 are warm-up.

**Intensity.** I = log2((n_events + 1) / (baseline + 1)). A **burst** is any 15-minute slot with I ≥ 1 (at least about double the usual activity for that time of day).

**Window measures per case:**
- in = slots with first_known in [t0, t1];
- pre = [t0 − 2 h, t0);
- measures are taken over the pair's regions.

**Measures:**
- **N1:** any burst in `in`;
- **N2:** any burst in `pre`;
- **N3:** the maximum I in `in` (continuous);
- **R:** relative tone = mean tone of the base currency's regions minus mean tone of the quote currency's regions over `in`, minus the same difference over the previous 28 days' mean (a change in relative tone). Example: for EURUSD, base EUR → EA and quote USD → US.

## Tests (paired: each movement against the mean of its controls; one-sided Wilcoxon; Holm across T1-T5)

- **T1:** N1, movements more than controls.
- **T2:** N2, movements more than controls (the strict "early" test).
- **T3:** N3, movements higher than controls.
- **T4:** N1, restricted to movements with **nothing scheduled** in FXI-2 (A = B = C = 0), against their controls.
- **T5 (direction):** among movements with \|R\| above its median, the share where sign(R) equals the pair's direction (base-currency news better → pair up). One-sided binomial test against 50%.

**Pass:** Holm p < .05 and the same sign in at least 4 of 6 years.

**Reporting:** by year, by pair, and by region (which economy's news burst).

## Interpretation (stated now)

- **T1/T3 pass, T2 fails:** news comes with the moves but not before them (as seen by GDELT), so it describes the cause without being early enough to trade.
- **T2 passes:** news activity visible before the swing starts, which is the stronger finding and must be tested forward (§18.3) and on 2021-2025 (V1) before it counts.
- **All fail:** unscheduled news (as GDELT measures it) does not explain the swings either. The remaining explanations are flows, positioning and liquidity, which our data observes only indirectly.

## Limits (stated now)

- GDELT event coding is noisy and can lag;
- news volume rises over the years (handled by the 28-day baseline);
- controls exist mainly in calmer regimes;
- all is discovery evidence (2015-2020).

## No rescue

Regions, baseline length, the burst threshold (I ≥ 1), the windows and the tests are fixed now. Any change is a new study ID.
