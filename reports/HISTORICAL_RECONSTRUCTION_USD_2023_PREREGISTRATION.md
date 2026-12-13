# Historical Reconstruction — USD, Calendar Year 2023: Pre-Registration

**Governed by RESEARCH_RULES.md §0.6.42** ("Full-fidelity historical reconstruction of the evolving information environment") and directly answers §0.6.43's own disclosed open item: *"Two honest paths to actually answering the main research question, neither yet started: (a) let the live framework keep accumulating real daily history... (b) the full-fidelity historical reconstruction already specified at §0.6.42."* **This document is path (b) beginning.** Owner-directed 2026-09-19, scoped via two explicit choices: **USD only** (not all 8 currencies) and **calendar year 2023** (not the full 2019-2024 span), both chosen for reasons stated in §1 below. Pre-registered in full, before any reconstruction is built or any result is seen, per this program's own standing discipline against re-specifying methodology after seeing results (RESEARCH_RULES.md §0.7).

---

## 1. Why this scope, disclosed honestly

**Why USD-only, not all 8 currencies.** §0.6.42's own binding constraint is the anti-hindsight risk: for the historical reconstruction to be trustworthy, every evidence item needs a source genuinely dated before the event it bears on, not a retrospective summary — and the section itself discloses this is a "genuinely harder problem for the past than for the present" specifically because live web search over historical periods returns hindsight-contaminated content (retrospectives, revised consensus figures). A direct data-asset check (2026-09-19) found: USD has a rich, structured historical economic calendar (`C:\Users\USER\Desktop\MNQ-Futures-trading\data\econ_calendar\Economic_calendar_US.csv`, 2015-2024, 54,493 rows, `actual`/`forecast`/`previous` columns populated from genuine historical vintage, not reconstructed after the fact — the same dataset already independently verified for timing accuracy at FX_H44) — this is the *only* currency for which §0.6.42's own anti-hindsight requirement can be satisfied rigorously and at scale without leaning on web search for the bulk of the evidence base. EUR has only a narrow German-ifo-specific dataset; JPY has only release-*timing* data (no actual/forecast values); the other five currencies (GBP, CHF, CAD, AUD, NZD) have no structured historical calendar asset at all in this environment. Attempting all 8 currencies now would mean 7 of them depending almost entirely on web-search-sourced "what was expected" evidence — exactly the failure mode §0.6.42 itself warns against. **USD-only is the tractable, rigorous starting point; multi-currency reconstruction is a natural, explicitly-planned extension once this pilot's own methodology is validated (§6).**

**Why calendar year 2023, not a longer or shorter window.** 2023 sits fully within both the econ-calendar's own coverage (2015-2024) and this project's own FX price-data coverage (Dukascopy 1-minute EUR/USD, GBP/USD, USD/JPY bars, 2019-2025, confirmed present for 2023 specifically) — no data-extension work required before starting. It postdates the COVID-era anomalies (2020-2021) that would otherwise contaminate a "does this generalize" reading with an unusually extreme regime, while still containing genuine, non-trivial macro activity (the tail of the Fed's 2022-2023 hiking cycle, several real inflation surprises, a banking-sector stress episode in March 2023) — a meaningfully harder test than a perfectly calm year would be. A full year (not a single quarter) gives enough release cycles (12 CPI prints, 12 NFP prints, 8 FOMC decisions, etc.) for the day-by-day state to show genuine accumulation and drift, while remaining tractable for a first attempt — a multi-year or full-history reconstruction is the natural next step once this pilot's own mechanics are confirmed to work (§6).

**What this pilot is NOT**: it is not, on its own, a full test of the main research question (§0.6.43) — one currency, one year, is a proof-of-concept for the *method*, not a definitive answer. Its own explicit purpose is to establish whether the reconstruction mechanics work end-to-end and whether the resulting day-by-day USD state shows any detectable ability to beat a naive baseline (§0.6.21) — a genuinely informative result either way, not a formality.

---

## 2. Evidence universe and inclusion rule

**Source**: `Economic_calendar_US.csv`, filtered to `currency == 'USD'` and `date` within `2023-01-01` through `2023-12-31` inclusive, further filtered to `importance in {'medium', 'high'}` (the `low`-importance rows are excluded — a pre-specified filter, not a post-hoc one, matching this program's own general practice of prioritizing releases with genuine, established market-moving reputations rather than every minor sub-metric).

**Inclusion rule, the operational form of §0.6.42's own anti-hindsight discipline**: a release is included in the reconstruction if and only if both its `actual` and `forecast` fields are non-empty for that specific row. This is a *stronger*, more mechanical form of the "genuinely dated-before source" requirement than web-search verification could provide — these are literal historical vintage records (the consensus figure the market actually had ahead of that specific release, as scraped and preserved at the time), not a retrospective reconstruction of what consensus "must have been." Rows with a missing `forecast` value are excluded outright, not approximated or backfilled from a later source — consistent with §0.6.42's own explicit instruction that "a historical reconstruction built from a smaller number of genuinely-dated sources is more trustworthy than a denser one built partly from hindsight."

**Known, disclosed coverage limitation**: an initial scan (2026-09-19) found 1,056 medium/high-importance USD rows in 2023 with both `actual` and `forecast` populated — concentrated among weekly series (jobless claims, oil inventories) by raw count, but flagship monthly releases (CPI and its sub-variants, NFP and its sub-variants, PPI, retail sales, ISM/PMI, GDP, Fed decisions) are confirmed present with real data, simply distributed across many distinctly-named sub-metrics rather than one row per release. The exact final count per event-type category will be reported transparently in the results write-up, not assumed in advance.

---

## 3. Event-type-to-dimension mapping (pre-specified, fixed before any result is seen)

Each included release is mapped to exactly one of the four state dimensions this pilot reconstructs (risk_sentiment and commodity_lean are explicitly OUT OF SCOPE for this USD-only pilot — see §7):

| Dimension | Event-name substrings (case-insensitive match against the `event` column) |
|---|---|
| `growth` | `gdp`, `retail sales`, `ism`, `pmi`, `durable goods`, `industrial production`, `capacity utilization`, `factory orders`, `philadelphia fed`, `philly fed`, `empire state`, `chicago pmi`, `housing starts`, `building permits`, `existing home sales`, `new home sales`, `consumer confidence`, `michigan consumer sentiment` |
| `inflation` | `cpi`, `ppi`, `pce price`, `core pce`, `import price`, `export price`, `unit labor cost` |
| `labor` | `nonfarm payroll`, `unemployment rate`, `average hourly earnings`, `adp`, `jolts`, `initial jobless claims`, `continuing jobless claims`, `challenger job cuts`, `labor force participation` |
| `policy_expectation` | `fed interest rate decision`, `fomc` |

A release whose own `event` name matches none of these substrings is excluded from the dimension-scoring pass entirely (not defaulted to a dimension by guesswork) — this mapping is fixed exactly as written here before the build script is run; any change discovered to be necessary once real output is seen (e.g., a genuinely mismapped event type) is logged as an explicit, disclosed post-hoc correction in the results write-up, never silently applied.

---

## 4. Causal, no-lookahead surprise scoring and state construction

**Per-release surprise score**: for each included release, compute `surprise = (actual_numeric - forecast_numeric)`, with unit/sign handling made explicit per event type (e.g., unemployment rate: a negative surprise, i.e. actual below forecast, is treated as a POSITIVE growth/labor signal — lower unemployment is stronger, not weaker; jobless claims: same inverted-sign treatment; all other included event types: a positive surprise, actual above forecast, is treated as directionally positive for that dimension). This sign convention is fixed here, before any output is seen.

**Standardization, strictly causal**: each release's raw surprise is z-scored against the trailing distribution of that SAME event type's own prior surprises within the reconstruction window only (a causal, expanding or rolling window computed using only releases with a date genuinely before the current one — no full-sample or centered z-scoring, which would leak future information into a historical point). The first 1-2 occurrences of any event type in the window (with no prior history to standardize against) are excluded from scoring until enough trailing history exists, a real, disclosed reduction in early-2023 coverage rather than an artificially inflated first-month reading.

**Daily dimension state, an explicit, mechanical form of the "update, never restart" discipline (§0.6.29)**: for each of the four dimensions, maintain a running exponentially-decayed weighted sum of standardized surprises, decay half-life = 10 trading days (a disclosed engineering-judgment parameter, not tuned against any result — see §6 for the planned robustness check). On a trading day with a new scored release in a given dimension, that dimension's own running score updates by adding the new standardized surprise; on a day with no new release in that dimension, the score simply decays toward zero at the fixed half-life, carried forward unchanged in direction — the same qualitative behavior the live daily workflow already implements manually, now made mechanical and reproducible for 250+ historical trading days at once.

**Overall USD state label**: on each trading day, the sign of the growth+inflation+labor+policy_expectation combined score (equal-weighted sum, a disclosed simplification — see §7) classifies that day as `strengthening` (positive) or `weakening` (negative); a combined score within ±0.25 standard deviations of zero (a pre-specified, not tuned, threshold) is classified `neutral`. This produces one label per USD-relevant trading day across all of 2023 — the actual "day-by-day reconstruction of relative currency strength and weakness" §0.6.42 calls for.

---

## 5. The test itself — beating a naive baseline (§0.6.21), checked against real historical FX outcomes

**Target series**: forward log returns of the DXY-equivalent USD direction, measured two ways for robustness — (a) the already-owned `dxy_daily_full_history.csv` (2007-2026-08 coverage, confirmed present) as the most direct USD-strength proxy; (b) the equal-combination of EUR/USD, GBP/USD, and USD/JPY (sign-adjusted per RESEARCH_RULES.md's own established `PAIR_USD_SIGN` convention: EUR/USD and GBP/USD inverted, USD/JPY not) using the already-owned 2023 Dukascopy 1-minute bars resampled to daily closes — reusing this program's own already-verified corpus (`downloader/data/processed/`), not a new data source.

**Horizons tested**: forward 1-day, 5-day, and 20-day returns from each classified day, matching this program's own general convention of testing multiple horizons rather than one chosen after seeing results.

**The naive baseline (§0.6.21)**: "assume no view" — the unconditional mean/median forward return across all of 2023, with no conditioning on the reconstructed state at all. **The comparison**: does the mean forward return on `strengthening`-labeled days exceed the unconditional mean (and, mirrored, does `weakening` fall below it) by a statistically detectable margin (block-bootstrap significance, reusing this program's own already-established `engine/features/significance.py` infrastructure) — this is the single specific test §0.6.42's own success criteria require, applied here for the first time to a genuine, mechanically-reconstructed day-by-day state rather than an isolated event.

**Reported regardless of outcome**: mean/median forward return by state label, sample size per label, block-bootstrap p-value at each horizon and target-series combination, and an explicit honest classification (SUPPORTED / PROMISING-EXPLORATORY / MARGINAL / NULL / REJECTED, the same seven-way taxonomy already governing every other hypothesis in this program) — a NULL result here is exactly as reportable and exactly as valuable as a positive one, per this program's own standing discipline (RESEARCH_RULES.md §71/§0.5.5).

---

## 6. Explicitly planned next steps, not undertaken in this pilot

Per §0.6.42's own closing instruction ("this work does not on its own authorize skipping ahead to Phase 3"), and to keep this pilot itself tractable and honestly scoped:

- **No parameter tuning against the result.** The decay half-life (10 days), the neutral-band threshold (±0.25 SD), and the equal-weighting of the four dimensions are all fixed here, before any result is seen. A parameter-robustness sweep (varying the half-life and threshold across a reasonable grid, mirroring this program's own established robustness-check convention) is a genuine, planned FOLLOW-UP step, run only after the primary pre-registered result is reported honestly first — never used to rescue a null finding by searching for a better-looking parameter choice.
- **No multi-currency extension yet.** Extending to EUR, GBP, or JPY requires either locating/building a similarly-structured historical calendar for each (a real, disclosed data-acquisition task, not yet scoped) or accepting web-search-sourced evidence with all of §0.6.42's own disclosed anti-hindsight risk for those currencies specifically — an explicit future decision, not defaulted into.
- **No trade-conversion or Phase 3 work.** This pilot answers exactly one question — does the reconstructed state beat a naive baseline — and nothing about entry, stop, exit, or position sizing follows from it regardless of outcome, per the phase-gate discipline this section itself reaffirms.

---

## 7. Explicitly disclosed simplifications versus the live daily workflow

Stated plainly so this pilot is never mistaken for a literal replay of the live process:

1. **risk_sentiment and commodity_lean are out of scope for this pilot** — the live framework's own six-dimension model is reduced to four (growth, inflation, labor, policy_expectation) here, since USD's own risk-sentiment evidence in the live workflow draws on qualitative VIX-level reasoning and commodity_lean is `not_applicable` for USD as the reserve currency in the live framework already — reintroducing risk_sentiment mechanically (e.g., from historical VIX levels) is a reasonable future extension, not attempted in this v1 pilot to keep the mapping in §3 tractable and fully pre-specifiable.
2. **The live workflow's own qualitative, narrative judgment (reading a headline, weighing its own genuine importance, cross-checking sources, catching hallucinated claims) is replaced here by a mechanical, numeric surprise-scoring rule.** This is a deliberate, necessary substitution to make 250+ trading days tractable at all — it is explicitly NOT claimed to be equivalent in quality to a human/LLM day-by-day qualitative read, only a reproducible, pre-specified proxy for it, honest about that gap.
3. **Equal-weighting across the four dimensions is a disclosed simplification**, not a considered judgment that all four matter equally to USD's own currency-relevant state — a reasonable default for a first pass, explicitly flagged as a candidate for future refinement (e.g., weighting `policy_expectation` more heavily, since FOMC decisions are this program's own established most market-moving release type) once the base methodology is confirmed to produce any signal at all worth refining.

---

**Status**: pre-registered, 2026-09-19. Build script and results to follow in a separate, dated report — this document is frozen once the build script is written; any genuine, disclosed deviation from it during implementation will be logged explicitly in the results write-up, never silently absorbed.
