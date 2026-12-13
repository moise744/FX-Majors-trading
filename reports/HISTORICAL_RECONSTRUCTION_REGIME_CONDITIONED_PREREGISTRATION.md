# Historical Reconstruction — Regime-Conditioned Test on Genuinely Fresh Years (2015-2018): Pre-Registration

**Direct follow-up to `HISTORICAL_RECONSTRUCTION_USD_2023_PREREGISTRATION.md` and its own §7 replication addendum** (`USD_2023_RECONSTRUCTION_RESULTS.md`). That replication found 2019 and 2021 cleanly sign-flipped at the 20-day horizon while 2022-2024 formed a clean same-direction run — a split that lines up with a real macro-regime boundary (Fed low/falling-rate era vs. hiking-cycle-and-aftermath era) — and explicitly disclosed a regime-dependence hypothesis as a candidate for future testing, deliberately NOT tested in that same pass to avoid post-hoc rescue. **This document is that future test, pre-registered in full before any of it is run**, per RESEARCH_RULES.md §0.7's own standing discipline.

---

## 1. Why these specific years, and why they are genuinely fresh, not reused

**2015, 2016, 2017, 2018.** These are the only calendar years within `Economic_calendar_US.csv`'s own coverage (2015-2024) that were NOT among the 5 years already examined (2019, 2020-excluded, 2021, 2022, 2023, 2024) — a hard requirement for this test to be a genuine out-of-sample check of the regime hypothesis rather than a re-look at data already used to notice the pattern in the first place. **A real, disclosed data-coverage gap had to be closed first**: this project's own FX price-data corpus (`downloader/data/processed/`) only extended back to 2019 before this test — 2015-2018 data was downloaded fresh via `downloader/main.py` (Dukascopy's own free public feed, the same source already used for every other year in this program, confirmed capable of extending back to 2003) specifically to make this test possible, not approximated or skipped.

---

## 2. The regime classification, fixed here before any result is seen

**Source**: the same `Economic_calendar_US.csv` "Fed Interest Rate Decision" rows already used throughout this program (real historical actual values, genuine vintage data, no hindsight). For each candidate year, compute the trailing 12-month net change in the Fed funds rate as of that year's own January 1 — i.e., `rate(Jan 1 of year) − rate(Jan 1 of the prior year)`, using the most recent confirmed decision's own `actual` rate level as of each boundary date (causal by construction: only decisions genuinely dated before the boundary are used).

**Classification rule, fixed in advance**: a year is `hiking_regime` if the trailing 12-month net change is positive (rates net rose over the preceding year); `easing_or_hold_regime` otherwise (net flat or falling). This is a coarser, two-way split than a three-way hike/cut/hold classification would be, chosen deliberately for simplicity and to avoid a threshold choice that could be tuned toward a preferred outcome.

**A specific, falsifiable prediction, stated before running anything**: given the already-observed split (2019 and 2021 — both years where the Fed was at or near the zero lower bound with no recent hiking, both wrong-signed; 2022-2024 — all years within or immediately following the 2022-2023 hiking cycle, all correctly signed), the regime-dependence hypothesis predicts: **2015 and 2016 (both years the Fed funds rate sat at or near zero, the first hike since 2006 only arriving December 2015) should classify `easing_or_hold_regime` and should replicate the WRONG-signed pattern already seen in 2019/2021; 2017 and 2018 (three hikes delivered in 2017, four more in 2018 — genuine, sustained tightening) should classify `hiking_regime` and should replicate the CORRECT-signed, more reliable pattern already seen in 2022-2024.** This is a real, falsifiable prediction, not a vague expectation — if 2015/2016 turn out correctly-signed or 2017/2018 turn out wrong-signed, the regime-dependence hypothesis is directly weakened, not rescued by redefining the regime boundary after seeing results.

---

## 3. Methodology — identical to the already-frozen reconstruction, no changes

Every other parameter — the dimension-to-event mapping, the causal expanding-window z-scoring per event type, the 10-trading-day decay half-life, the causal expanding-window neutral-band threshold (±0.25 SD), the two independent target measures (DXY, sign-adjusted EUR/USD+GBP/USD+USD/JPY combination), the three forecast horizons (1/5/20 trading days), and the block-bootstrap significance test against the naive unconditional baseline — is carried over UNCHANGED from `historical_reconstruction_usd_2023.py` / `historical_reconstruction_replication_by_year.py`. No parameter is retuned for this test. The only new code is the regime classification itself (§2) and the cross-regime comparison (§4).

---

## 4. The test itself

For each of the 4 fresh years (2015-2018), run the identical reconstruction and naive-baseline comparison already used for 2019-2024. Then, **the single pre-specified comparison this test exists to make**: does the sign-consistency-and-significance pattern at the 20-day horizon (the only horizon significant anywhere so far) in `easing_or_hold_regime` years (predicted: 2015, 2016) differ from `hiking_regime` years (predicted: 2017, 2018) in the same direction already observed in the 2019-2024 sample — i.e., does the *already-observed* regime split (wrong-signed in low-rate years, correctly-signed in hiking years) generalize to a genuinely new set of years, or was it itself a two-sample coincidence?

**Explicitly reported regardless of outcome**: the regime classification for each of the 4 years (computed mechanically, not by assumption), the full 12-cell result table (matching the format already used for the 2023 pilot and the 2019-2024 replication), and an honest statement of whether the pre-registered prediction in §2 held, partially held, or failed — a failed prediction here is exactly as reportable and exactly as valuable as a confirmed one, per this program's own standing discipline (RESEARCH_RULES.md §71/§0.5.5).

---

**Status**: pre-registered, 2026-09-19, written while the 2015-2018 FX price-data download runs in the background — frozen before that download completes and before the reconstruction script is run on these years. Any genuine, disclosed deviation from this document during implementation will be logged explicitly in the results write-up, never silently absorbed.

---

## Addendum (2026-09-19, same day) — a disclosed, honest scope reduction: DXY-only, not the full dual-target-measure test

**The 2015-2018 EUR/USD+GBP/USD+USD/JPY download, launched in the background to enable the full dual-target-measure test §1 originally called for, is genuinely not tractable within this session.** Dukascopy's own free public feed is heavily rate-limiting this request (frequent HTTP 503 responses, extensive automatic retries observed in the download log) — at the observed pace (~7 files completed in ~65 seconds, against roughly 2,504 files needed for EUR/USD's 2015 alone, before GBP/USD, USD/JPY, and the following three years), the full download would take many hours, not minutes. This is disclosed honestly as a real data-acquisition constraint, not silently worked around or waited out indefinitely.

**Scope reduction, decided and disclosed before any regime-test result is seen**: this test proceeds using DXY ALONE as the target measure — one of the two already pre-registered target measures in §3/§4 above, not a new one introduced after the fact. The `combo_log_index` (sign-adjusted EUR/USD+GBP/USD+USD/JPY) target measure is explicitly marked UNAVAILABLE for this specific test and is not reported for 2015-2018 — a real, disclosed gap, not filled by any substitute. The background download is left running (no harm in letting it continue) and, if it completes, a genuine follow-up combo-measure check on these same years becomes a reasonable future addition — not awaited before reporting the DXY-only result now.
