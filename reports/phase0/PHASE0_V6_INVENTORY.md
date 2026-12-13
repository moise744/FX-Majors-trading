# Phase 0 inventory for the v6 Information Research System (2026-11-14)

Scope: everything owned on this machine that the v6 programme (RESEARCH_RULES.md §22, phase 0) can use, in both project folders, with its point-in-time (PIT) quality and the gaps against the v6 needs (8 currencies, replay from 2015). Built by listing every data folder and reading the date range and columns of every CSV (no results computed, no prices joined to information).

PIT quality codes:
- **FP** = first prints / vintages with publication dates (usable in the replay);
- **CAL** = release dates only (usable as event times);
- **REV** = today's revised values only (not usable as first prints; context only);
- **MKT** = market series (usable from its own close or publication).

## 1. Prices (the outcome data)

| Data | Coverage | Notes |
|---|---|---|
| Dukascopy 1-minute bid + spread, `downloader/data/processed/<pair>_m1_<year>.csv` | **EURUSD, USDJPY, GBPUSD, USDCHF, USDCAD, AUDUSD, NZDUSD, 2015-2025** (77 files) | UTC; columns timestamp, OHLC, volume (quote ticks), spread. 2026 deliberately not downloaded (V3 sealed). Data-quality checks from v4 Phase 0 in `reports/phase0/fx_data_quality_by_pair_year.csv` and `fx_spread_by_hour.csv` |
| Crosses (21) | Not downloaded | Can be built from the USD legs for research; real cross spreads are needed for costs (Dukascopy offers cross history for free; a later download) |
| Dukascopy ticks | EURUSD and USDJPY, 474 hour-files each, US 08:30 release hours 2015-2023 | Release days only |
| FXCM 1-minute bid/ask (second source) | EURUSD and USDJPY, 2020 (52 weeks each) | Independent of Dukascopy (FXE-8). Other pairs and years are free to download later |
| HistData EURUSD 2020 | One year | Not independent (a copy of Dukascopy) |

## 2. Information items already held

### 2.1 United States

| Item | File | Coverage | PIT |
|---|---|---|---|
| Payrolls first prints (BLS archive) | `data/prerelease/bls_empsit/first_prints.csv` | 143 releases, 2014-01 → 2025-12 | **FP** |
| Jobless claims first prints (ALFRED) | `data/prerelease/claims/claims_first_prints.csv` | 738 weeks, 2011-10 → 2025-12 | **FP** |
| Philadelphia Fed survey first prints (ALFRED) | `data/prerelease/philly/philly_first_prints.csv` | 106 releases, 2015-04 → 2024-01 | **FP** |
| Atlanta Fed GDPNow archive + BEA advance GDP | `data/prerelease/gdpnow/gdpnow_items.csv` | 1,920 items, 2014-06 → 2026-06 | **FP** (dates only; used from 16:15 ET) |
| Cleveland Fed inflation nowcast | `data/prerelease/cleveland_nowcast/` (and the MNQ project copy) | One JSON snapshot holding the full history 2013 → 2026-10 | **FP** as daily vintages (check per day) |
| **US economic calendar with actual, consensus forecast and previous** (investing.com, third-party) | `../MNQ-Futures-trading/data/econ_calendar/Economic_calendar_US.csv` | 54,493 rows, **2015-01 → 2024-12**; 4,821 high-importance events, **81% with a consensus forecast**; times in Central European time | **CAL + consensus proxy.** Provenance: a scraped dataset, values as shown at scrape time. The "actual" is likely the first print and the "forecast" the consensus near release, but neither is verified. Must be spot-checked against the BLS/ALFRED first prints before use (§10.3, programme H) |
| CPI and payroll release dates | `data/econ_calendar/` | CPI 2008-2024; NFP 2004-2024 | **CAL** |
| FOMC statement dates | `data/events/fomc_meeting_dates.csv` | 2008 → 2026 scheduled | **CAL** |
| FOMC statements and minutes text | `../MNQ-Futures-trading/data/external_macro/fomc_*_2020_2023.jsonl`, `fomc_raw_html/` | 2020-2023 | Text with dates (the start of the text store; 2015-19 missing) |
| Treasury coupon auctions | `../MNQ-Futures-trading/data/treasury_auctions/coupon_auctions_2011_2025.csv` | 2011-2025 | **FP** (results at 13:00 ET) |
| Fed balance-sheet components (H.4.1) | `data/fed_liquidity/h41_nl_2013_2023.csv` | 2013-2023 weekly | **FP** (Thursday 16:30 ET) |
| FRED series (ICSA, PAYEMS, INDPRO, RSAFS, UMCSENT, HOUST, DGORDER, JTSJOR, NFCI, CFNAI, M2, oil, yields) | `../MNQ-Futures-trading/data/external_macro/fred_*.csv` | Long history | **REV** for macro series (today's values); **MKT** for yields, oil and VIX |

### 2.2 Euro area

| Item | File | Coverage | PIT |
|---|---|---|---|
| ECB decision dates | `data/events/ecb_monetary_policy_decisions.csv` | 100 decisions, 2014-2025 | **CAL** |
| Germany ifo: vintage workbook and surprise calendar with consensus | `../MNQ-Futures-trading/data/eur_germany_ifo/` | Vintage file (to check); consensus calendar mainly 2024-25 | **FP** (partial) |
| France INSEE business climate, Italy, Spain, Netherlands confidence | `../MNQ-Futures-trading/data/eur_*` | Various | Mostly **REV** (Eurostat/OECD current values); INSEE release dates partial |
| German state CPIs, flash HICP vintages | None | — | **Gap** (FXE-6 was BLOCKED) |

### 2.3 Japan

| Item | File | Coverage | PIT |
|---|---|---|---|
| BoJ decision dates | `data/events/boj_policy_decisions.csv` | 151 decisions, 2011-2025 | **CAL** |
| MoF weekly securities flows (+ 3 vintages) | `data/flows/mof_weekly_securities.csv` | Weekly | **FP** (Thursday 08:50 JST); Shift-JIS encoding |
| Japan customs provisional trade calendar | `../MNQ-Futures-trading/data/jpy_trade_stats/` | Calendar + raw releases | **CAL** |
| Japan business confidence (OECD) | `../MNQ-Futures-trading/data/jpy_business_confidence/` | Monthly | **REV** |
| Tokyo CPI, national CPI first prints, MoF intervention records | None | — | **Gap** |

### 2.4 Other currencies

| Currency | Held | PIT | Gap |
|---|---|---|---|
| GBP | ONS Revolut card-spending and footfall editions (2024, 2026) | **FP** for the two editions only | ONS CPI, labour, GDP first prints; BoE decisions and vote splits |
| CHF | SNB weekly sight deposits (19,430 rows); Swiss trade statistics 1980-2025 | **FP** (deposits, Monday) / **REV** (trade) | SNB decisions, FSO CPI |
| CAD | Canada Energy Regulator crude exports; EIA imports from Canada | **REV** | StatCan labour and CPI first prints and times; BoC decisions |
| AUD | ABS labour force release dates 2020-2024 | **CAL** | 2015-19 dates; CPI; RBA decisions |
| NZD | None | — | Stats NZ releases; RBNZ decisions; GlobalDairyTrade results |
| China | None | — | NBS and Caixin PMIs |

### 2.5 Cross-currency and market series

| Item | File | Coverage | PIT |
|---|---|---|---|
| BIS policy rates (8 currencies, daily) | `data/macro_fundamental/bis_policy_rates_daily.csv` | 2014-06 → 2026-09 | **MKT** (for swap modelling and policy state) |
| 2-year government yields (8 currencies, daily) | `data/macro_fundamental/yields_2y_daily*.csv` | 1999 → 2026-09 | **MKT** (the policy-expectation gauge, §11) |
| BIS REER, ECB reference FX rates, OECD rates and real series | `data/macro_fundamental/` | Long | **MKT** / **REV** |
| CFTC COT (financial futures, by currency and trader type) | `../MNQ-Futures-trading/data/cftc_cot/`, `cot/` | Weekly | **FP** (Friday 15:30 ET) |
| VIX, VIX3M, VXN, VIX1D, VVIX (CBOE) | `../MNQ-Futures-trading/data/cboe/` | Long | **MKT** |
| Economic Policy Uncertainty index | `../MNQ-Futures-trading/data/external_macro/epu_*` | Monthly | **REV** |
| MNQ 1-minute futures (Databento) | MNQ project | 2020-2025 (+ Jan-May 2026) | **MKT** (equity input from 2020 only; none 2015-19) |
| S&P 500, Russell, copper, gold, BTC daily | MNQ `external_macro`, `gold`, `copper` | Long | **MKT** (daily only) |

## 3. Code and tests

- `engine/pit.py` (`asof`, `information_state`, `release_first_known`); `engine/corpus.py` (price loader); `engine/ticks.py`; `engine/risk.py`; `engine/bracket.py`; `engine/usd_index.py`; `engine/carry_portfolio.py`; `engine/features/` (sessions, significance).
- Tests: 17 pass (`tests/`, PIT, risk, bracket, ticks, carry).
- **Missing for v6:** `engine/info/` (collectors, raw store, manifests, parsers, item store), `engine/movements/` (detector, controls, dossiers), the replay runner (§9.4), the house-view log.

## 4. What the replay can use from 2015 today

- **Usable from 2015 now:** US payrolls, claims, GDPNow, Cleveland Fed nowcast, Philly Fed (from April 2015), Treasury auctions, FOMC/ECB/BoJ decision dates, MoF flows, SNB deposits, COT, 2-year yields, policy rates, VIX; prices for all 7 USD majors.
- **A consensus proxy for US releases 2015-2024** (the investing.com calendar), pending verification. This is the most important find: it makes the "house view versus consensus" test (§10.3) and programme H possible for the US at once.
- **Missing for 2015 (to backfill in phase 3, if the sources keep history):**
  - euro area: flash HICP and country CPIs, PMIs (headlines), ECB statements text;
  - Japan: Tokyo and national CPI first prints, MoF intervention records, BoJ statements text;
  - UK, Canada, Australia, New Zealand, Switzerland: first prints and decision dates;
  - China PMIs;
  - FOMC text for 2015-19;
  - consensus outside the US;
  - news (GDELT);
  - cross spreads.

## 5. Gate decision (phase 0)

**PASS, with gaps named.** The price data covers the full replay period for all seven USD majors. The US information layer is strong enough to start. The other economies are mostly calendar-only or missing, which is the main work of phases 1 and 3. Nothing here is DATA-LIMITED yet: whether those gaps can be filled from free sources with point-in-time history is exactly what phase 1 checks.

**Next (phase 1):** the professional source map and the Source Registry for all nine economies plus China. That means testing reachability, terms, history depth and timestamps for each source, starting with the ones that fill the 2015 gaps above.
