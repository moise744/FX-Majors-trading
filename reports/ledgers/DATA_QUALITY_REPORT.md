# Data Quality Report (RESEARCH_RULES.md v4 §18)

| Dataset | Period | Checks run | Findings | Fit for purpose? |
|---|---|---|---|---|
| Dukascopy 1-min bid + spread, 7 USD majors | 2015-2025 | duplicates, intra-week gaps, flat bars, spread sign, spread by year/hour (`scripts/fxf_phase0_data_quality.py`) | 0 dups; no intra-week gaps; flat 1-8% (USDCHF highest); spreads tight (EURUSD ~0.3 pip); 17:00 NY rollover spreads 3-10x | Yes (broker quotes; retail costs higher, use the v4 §16 defaults) |
| Same, missing ask side | 2015-2025 | NaN spread count per file | Whole days (multiples of 1,440 minutes) lack the spread on all 7 pairs, about 1-8 days per pair-year (e.g. GBPUSD 2017 8 days); bid prices intact | Yes, with rule: fill with the pair's median spread for measurement; disclose. Phase 0 check counted zero spreads but missed NaN (lesson: count NaN too) |
| Fed H.4.1 Tables 1 and 5 (WALCL, TGA, RRP Others), `data/fed_liquidity/h41_nl_2013_2023.csv` | 2013-05 to 2023-12 | units (multiplier 1e6), no NaN, all Wednesdays, boundary values vs known levels | 555 weeks, 0 NaN, all Wednesdays; boundary values as expected | Yes (FXF-14) |

## FXE-8 second-source check (2026-11-09)
- **HistData.com** EURUSD 2020: clock = EET broker server time minus 7 h (not the documented fixed UTC-5); after alignment identical to Dukascopy (correlation 1.000, 0.00-pip differences). Not an independent source. 60 duplicate timestamps.
- **FXCM** public 1-minute bid/ask candles (UTC), EURUSD and USDJPY 2020: independent; bid closes median 0.1 pip apart, 99th percentile about 1 pip; 1-minute return correlation 0.99; FXCM raw spreads 0.1-0.2 pip vs Dukascopy 0.3. FX_H49 gross effect reproduces in sign and size.

## investing.com US economic calendar, SRC-60 (2026-11-14)
- **File:** `../MNQ-Futures-trading/data/econ_calendar/Economic_calendar_US.csv`. 54,493 rows, 2015-01-01 → 2024-12-31, US only. Third-party scrape; the date of the scrape is unknown.
- **Clock:** a **fixed UTC+1** clock, not Europe/Berlin. Initial claims (08:30 ET) appear at 14:30 in US winter, 13:30 in US summer, and 13:30 in the weeks when only the US is on daylight time.
- **Actual values:**
  - initial claims match the ALFRED first prints in **520 of 520** releases;
  - nonfarm payrolls match ALFRED first prints on all releases checked, including the two that the BLS-archive file had wrong (ART-FX-1).
  - So "actual" behaves like the first print.
- **Consensus ("forecast"):** present for every payroll and claims release, and for 81% of high-importance events. When each forecast was formed is not recorded. It is stored as `consensus-as-scraped`, known one minute before the release.
- **Coverage gap:** medium and high importance only in the item store; non-US currencies are not covered.
- **Item store** (`scripts/build_items_us.py`, parser v1): 16,260 actual items, 9,354 consensus items.

## US nonfarm payrolls inputs, validated 2026-11-29 (release-surprise program, step 1)

- **Actual vs official first print:** investing.com calendar "actual" for 120 NFP releases (2015-01 → 2024-12) vs ALFRED PAYEMS first-release vintages (`data/items/us_payrolls.parquet`): **119/120 exact; the other (2020-05-08) −20,537k vs −20,500k = rounding of the ALFRED level difference**. → The calendar actual = the first print (not revised data). PASS.
- **Consensus is genuine pre-release:** independent contemporaneous sources match the calendar forecast within 2k:
  - 2019-09-06: 160K vs Reuters poll 158K and ForexLive 160K;
  - 2021-01-08: 71K vs Refinitiv 71K (Econoday 50K);
  - 2024-02-02: 187K vs 185K (EY);
  - 2024-03-08: 198K vs 198K (CNBC).
- **Leakage check:** forecast equals actual on 1 of 120 releases; corr(forecast, actual) 0.89; median |surprise| 58k. No sign of the forecast having been filled in after the fact. PASS.
- **Clock:** the calendar uses a fixed UTC+1 clock (already documented above). The FX item store converts it correctly for 119/120 NFP releases.
- **The exception, a source error:** 2020-03-06 is listed at 13:30 (= 07:30 EST, an hour early; the US was still on winter time). **Rule: NFP time = the official 08:30 New York from the BLS schedule, never the calendar clock.**
- **Cross-programme warning:** MNQ v23.149 read this calendar as Europe/Berlin. In summer that shifts the times by one hour. Its 10:00-release grouping is therefore imprecise. The result was NULL, so no conclusion changes; the caveat is recorded.

## EIA retail gasoline, weekly (FRED GASREGW), validated 2026-11-29
Fetched with the generic client name; 1,893 Mondays 1990-08-20 → 2026-11-23, 0 gaps over 7 days, 6 missing values. Spot checks: record $5.006 on 2022-06-13 (matches EIA's published record); April 2020 $1.92 → $1.77 (matches). Used from its date + 1 day (EIA publishes Monday afternoon). PASS.

## Forex Factory calendar archive (Hugging Face Tropstan/Forex_Factory_Calendar, MIT), validated 2026-11-29
- File `data/forexfactory_hf/forex_factory_cache.csv`, commit 501bd289, sha256 f4e92bca…faf5e; 83,427 events 2007-01-01 → 2025-04-07, all currencies; 54,678 with a forecast. Fetched with the generic client name; CSV only, no code run.
- **Clock: NOT usable for time of day.** About 30% of rows (including every NFP since 2012) carry 00:00 Asia/Tehran, i.e. date only; converting that to New York moves the release to the previous evening. Other rows have inconsistent times (UK CPI shown at 09:30 London after the 2018 move to 07:00). **Rule: use only the date as written; take the release time from the official schedule.**
- **Actuals:** vs the validated investing.com US calendar, 120/120 agree for NFP, CPI m/m, Retail Sales m/m, unemployment rate. Vs official first prints: UK CPI y/y 96.4% (111 overlapping releases), UK core CPI 95.5%, Canada unemployment 99.2% (122).
- **Forecasts:** a different consensus snapshot from investing.com. NFP median |difference| 2k (p90 15k, one 250k outlier to drop), correlation 1.0, surprise-sign agreement 99.2%; CPI m/m 102/119 identical, sign agreement 88.2%; Retail Sales 82/120 identical, sign agreement 92.5%. No second forecast source exists for non-US series; leakage check: forecast = actual on 0-1% of employment releases, 2-29% for rounded series (CPI, unemployment), 85-96% for policy rates (expected).
- Note: four "poll" values typed from memory during this check were not used as validation (one contradicted the verified 2026-11 spot check).
- **Verdict:** PASS for dates, actuals and forecasts at the surprise-sign level; FAIL for time of day.

## Indeed Job Postings Index point-in-time vintages, validated 2026-11-29
Source: github.com/hiring-lab/job_postings_tracker (git history, data only). 376 first-parent commits; the national aggregate index exists from 2021-02-04 (305 vintages per country for US/CA/AU/GB/DE; EA only from 2025-08). Column generations `pct_chng_feb_1` → `seasonally_adjusted_pct_chng_feb_1` → `indeed_job_postings_index_SA`, all seasonally adjusted % change since 2020-02-01 (README at each stage). Each vintage ends a median 5 days (max 19) before its commit. Second source: ALFRED IHLIDXUS vintages 2023-06-15 / 2024-06-14 / 2025-06-13 equal the GitHub vintages exactly over 201 days (max |diff| 0.000). Revisions between first and latest publication: median 0.01-0.25, max 3.1 (US) to 24.7 (DE) index points. PASS (use vintages only).

## CFTC legacy futures-only reports 1986-2025, validated 2026-11-29
Official cftc.gov history files (deacot1986_2016 + annual 2017-2025). Contracts by code: JPY 097741, EUR 099741, GBP 096742, CHF 092741, CAD 090741, AUD 232741, NZD 112741, gold 088691. Open interest equals the separately downloaded TFF reports for EUR, GBP, JPY on 807/807 overlapping weeks (max |diff| 0). Biweekly before 1993, weekly after (no gaps 1993+). Code 099741 before 1999 is the ECU contract → excluded. PASS.
