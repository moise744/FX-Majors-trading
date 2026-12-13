# Source Registry (RESEARCH_RULES.md v6 §8)

The v4 registry (22 candidates) is archived verbatim at `reports/archive/SOURCE_REGISTRY_v4_ARCHIVE.md`; its findings are carried into the rows below.

Built 2026-11-14 (phase 1, first pass). Reachability was probed from this machine with a generic client name (`fx-research-collector/1.0`, no personal details). "Probe" gives the HTTP result. A 404 on a guessed page URL means **the route still has to be found**, not that the source has no history.

**Columns:**
- **PIT history:** FP = first prints or vintages with dates; CAL = dates only; REV = revised values only; LATEST = only today's values via API.
- **Replay from:** the first year this source can enter the 2015 replay (§9.4).
- **Collect:**
  - AUTO = API or bulk file;
  - PAGE = release pages (parse);
  - OWNER = needs the owner (registration or terms);
  - NO = do not collect.
- **Tiers:** S = scheduled and market-moving; A = early or partial information; B = market-implied or cross-market; C = context.

## United States (USD)

| ID | Source | Tier | Measures | Publication time | PIT history | Replay from | Collect | Probe / status |
|---|---|---|---|---|---|---|---|---|
| SRC-1 | BLS Employment Situation (payrolls, unemployment, earnings) | S | Labour | 1st Fri 08:30 ET | FP (BLS archive; owned 2014-2025) | 2015 | AUTO (ALFRED) + PAGE | Owned; ALFRED reachable |
| SRC-2 | DOL weekly jobless claims | A | Labour, weekly | Thu 08:30 ET | FP (ALFRED; owned 2011-2025) | 2015 | AUTO | Owned |
| SRC-3 | BLS CPI | S | Inflation | ~10th-15th 08:30 ET | FP (ALFRED vintages of CPIAUCSL / CPILFESL) | 2015 | AUTO | ALFRED reachable; to fetch |
| SRC-4 | Cleveland Fed inflation nowcast | A | Daily CPI/PCE nowcast | Daily ~10:00 ET | FP (owned 2013-2026) | 2015 | AUTO | Owned |
| SRC-5 | Atlanta Fed GDPNow | A | GDP nowcast | After releases (dates) | FP (owned 2014-2026) | 2015 | AUTO | Owned |
| SRC-6 | NY Fed Staff Nowcast | A | GDP nowcast | Fri ~11:45 ET | FP from 2016 (to verify; the model was relaunched in 2023) | 2016? | AUTO | Page 200; archive route to find |
| SRC-7 | Regional Fed surveys (Empire, Philly, Richmond, Kansas City, Dallas) | A | Early activity | Mid-month 08:30/10:00 ET | FP (ALFRED; Philly owned 2015-2024) | 2015 | AUTO | ALFRED reachable |
| SRC-8 | ADP employment | A | Payroll estimate | Wed 08:15 ET | FP only via the investing.com calendar (SRC-60); ALFRED depth is short | 2015 (via SRC-60) | Owned file | v4: DATA-LIMITED except via the calendar |
| SRC-9 | Census retail sales, durable goods; BEA GDP, PCE | S | Activity, inflation | 08:30 ET | FP (ALFRED) | 2015 | AUTO | To fetch |
| SRC-10 | FOMC statements, minutes, press-conference transcripts | S | Policy (text) | Statement 14:00 ET; minutes 14:00 ET three weeks later | FP (Fed archive pages by year from 2015) | 2015 | PAGE | `fomchistorical2015` 200. Text owned 2020-23 only |
| SRC-11 | Fed speeches (Fed calendar, BIS central-bank speeches) | C | Policy tone (text) | Delivery time | FP (dated archives) | 2015 | PAGE | BIS 200 |
| SRC-12 | Treasury daily par yield curve | B | Market rates | After close | MKT (daily CSV by year) | 2015 | AUTO | 200 for 2015 |
| SRC-13 | Treasury auction results | B | Demand for debt | 13:00 ET | FP (owned 2011-2025) | 2015 | Owned | NULL as an FX signal (FXE-2) |
| SRC-14 | NY Fed Survey of Consumer Expectations | A | Inflation expectations | Monthly, ~2nd Mon 11:00 ET | FP (dated releases from 2013) | 2015 | PAGE | 200 |
| SRC-15 | Indeed Hiring Lab job postings | A | Labour demand, daily | Updated weekly (GitHub) | FP via the **git history** (each commit is a vintage), from 2020 | 2020 | AUTO | Repository reachable; raw files blocked on one URL (retry) |

## Euro area (EUR)

| ID | Source | Tier | Measures | Publication time | PIT history | Replay from | Collect | Probe / status |
|---|---|---|---|---|---|---|---|---|
| SRC-20 | Eurostat flash HICP and GDP flash (euro indicators releases) | S | Inflation, growth | 11:00 CET | FP via the dated news releases (archive pages from 2015 reachable) | 2015 | PAGE | Release pages 200 |
| SRC-21 | ECB Real-Time Database (RTD) | A | Vintages of euro-area macro series | Updated twice a year | **Vintages 2001-2014 as files; from 2015 the API returns only the latest values** (probe: one value per month). Vintage route for 2015+ to verify | ? | AUTO | API 200; LATEST only so far |
| SRC-22 | German state CPIs and Destatis flash | A | Inflation inside the month | ~10:00-14:00 CET on flash day | FP if the state offices' release pages are archived (to check per state) | ? | PAGE | Destatis home 200, press pages 403 to our client: to check politely |
| SRC-23 | France INSEE, Spain INE, Italy ISTAT flash CPIs | A | Country inflation before the euro flash | 07:45-11:00 CET | FP via the dated release archives (to check) | ? | PAGE | To probe |
| SRC-24 | ifo, ZEW, PMIs (headlines) | A | Surveys | ifo ~24th 10:00 CET; ZEW Tue 11:00; PMI flash ~23rd | ifo vintage file partly owned; ZEW and PMI first prints only via release pages; **PMI history is paid** | partial | PAGE | ifo/ZEW timeouts; S&P PMI 403 |
| SRC-25 | Bundesbank weekly activity index | A | Weekly activity | Weekly | Vintages to check | ? | AUTO | 200 |
| SRC-26 | ECB decisions, press conferences, accounts | S | Policy (text) | Decision 13:15 CET (14:15 from 2022), press conference 13:45/14:45 | FP (dated archive) | 2015 | PAGE | 200; decision dates owned 2014-2025 |
| SRC-27 | ECB Survey of Professional Forecasters | C | Professional expectations (quarterly) | Dated releases | FP | 2015 | AUTO | 200 |

## Japan (JPY)

| ID | Source | Tier | Measures | Publication time | PIT history | Replay from | Collect | Probe / status |
|---|---|---|---|---|---|---|---|---|
| SRC-30 | Statistics Bureau CPI, national and **Tokyo** | S/A | Inflation (Tokyo ~3 weeks early) | Fri 08:30 JST | FP via dated release pages; **e-Stat API needs an application ID (registration with personal details → owner decision)** | ? | PAGE or OWNER | Index page 200 |
| SRC-31 | **MoF foreign-exchange intervention operations** | S (event) | Actual interventions, daily amounts since April 1991 | Monthly/quarterly disclosure (the intervention day itself is known only afterwards, unless announced) | FP (CSV) | 2015 | AUTO | **CSV 200** (Shift-JIS) |
| SRC-32 | MoF verbal warnings (official statements) | A | Escalation before intervention | Statement time | Text with dates (MoF and news) | ? | PAGE | To map |
| SRC-33 | MoF weekly portfolio flows | C | Securities flows | Thu 08:50 JST | FP (owned + 3 vintages) | 2015 | Owned | NULL (FXF-1) |
| SRC-34 | BoJ statements, Summary of Opinions, outlook reports; Tankan | S | Policy (text), survey | Decision ~noon JST (no fixed time) | FP (dated archive) | 2015 | PAGE | 200; decision dates owned 2011-2025 |

## United Kingdom (GBP)

| ID | Source | Tier | Measures | Publication time | PIT history | Replay from | Collect | Probe / status |
|---|---|---|---|---|---|---|---|---|
| SRC-40 | ONS CPI, labour market, GDP, retail sales | S | Inflation, labour, activity | 07:00 UK | **FP: ONS keeps "previous versions" of each time series** (CPI page lists versions back to at least December 2015) | 2015-16 | AUTO | 200 |
| SRC-41 | Bank of England decisions, vote splits, minutes, Monetary Policy Report | S | Policy | 12:00 UK | FP (dated archive; Bank Rate database 200) | 2015 | PAGE | Bank Rate 200; minutes route to find |
| SRC-42 | ONS real-time indicators (card spending, footfall) | A | Weekly activity | Thursdays | FP from 2020 (editions) | 2020 | AUTO | 2 editions owned |

## Switzerland, Canada, Australia, New Zealand, China

| ID | Source | Tier | Measures | Publication time | PIT history | Replay from | Collect | Probe / status |
|---|---|---|---|---|---|---|---|---|
| SRC-50 | SNB decisions and press releases | S | Policy | Quarterly 09:30 CET (10:30 before 2022 to verify) | FP (2015 press releases reachable, incl. 15 Jan 2015 floor removal) | 2015 | PAGE | 200 |
| SRC-51 | SNB weekly sight deposits | C | Intervention proxy | Mon | FP (owned 2009-2026) | 2015 | Owned | NULL (FXF-2) |
| SRC-52 | Statistics Canada (LFS, CPI, GDP) via *The Daily* | S | Labour, inflation | 08:30 ET | **FP: *The Daily* archive pages by date from 2015 reachable** (e.g. 2015-01-09 LFS) | 2015 | PAGE | 200 |
| SRC-53 | Bank of Canada decisions and MPR | S | Policy | 10:00 ET (09:45 for MPR days) | FP (2015 press releases reachable) | 2015 | PAGE | 200 |
| SRC-54 | ABS labour force, CPI (quarterly and monthly indicator) | S | Labour, inflation | 11:30 AEST/AEDT | FP via previous-release pages (route to find) and the ABS data API (current values) | ? | AUTO + PAGE | API 200; release-archive route to find |
| SRC-55 | RBA decisions, minutes | S | Policy | 14:30 Sydney (14:30 AEST/AEDT) | FP (dated) | ? | PAGE | **403 to our client**: check terms or try another route |
| SRC-56 | Stats NZ (CPI, labour, GDP) | S | Quarterly macro | 10:45 NZT | FP via release pages (route to find); CSV downloads current | ? | PAGE | Downloads page 200 |
| SRC-57 | RBNZ decisions | S | Policy | 14:00 NZT | FP (dated) | ? | PAGE | Main page 200; history route to find |
| SRC-58 | GlobalDairyTrade auction results | A | Dairy prices | Every 2nd Tue ~14:00-16:00 UTC | FP (auction results archive since 2008, route to find) | ? | PAGE | Results page 200 |
| SRC-59 | China NBS PMIs; Caixin PMI | A (input) | Activity | NBS 09:30 Beijing on the last day of the month; Caixin 09:45 on the 1st | NBS release pages (route to find); **Caixin history paid**; S&P 403 | ? | PAGE | NBS index 200 |

## Expectations, consensus, cross-market and news (all currencies)

| ID | Source | Tier | Measures | PIT history | Replay from | Collect | Probe / status |
|---|---|---|---|---|---|---|---|
| SRC-60 | **investing.com US economic calendar** (owned file: actual, consensus forecast, previous) | B | Consensus proxy, US | 2015-2024, 81% of high-importance events with a forecast; provenance third-party, values as scraped | 2015 | Owned file only | **Verify against first prints before use.** New collection from investing.com: OWNER (terms not confirmed; robots.txt returned empty) |
| SRC-61 | Forex Factory calendar (all currencies: actual, forecast, previous) | B | Consensus proxy, all 8 currencies | — | — | **NO** | **Not permitted (owner checked the Terms of Service, 2026-11-18; terms last updated Feb 2023):** the calendar, including historic data, is the "Fair Economy Economic Database", protected by database copyright; copying or redistributing it, in part or whole, needs written consent; access by any method other than their interface is not allowed; scripts are actively blocked (403). Recorded as a limit; never collected |
| SRC-62 | Kalshi prediction markets (CPI, Fed decisions, payrolls) | B | Market-implied expectations | API 200: CPI from **Aug 2021**, Fed from **Dec 2021**, payrolls from **Dec 2024** | 2021+ (check years only) | AUTO (public API) | Too late for 2015-2020 discovery; useful for V1, V2 and F |
| SRC-63 | 2-year yields, 8 currencies (owned) and policy rates (BIS) | B | Policy expectations | MKT daily, 1999-2026 | 2015 | Owned | Intraday DATA-LIMITED |
| SRC-64 | CFTC COT financial futures | C | Positioning | FP (owned) | 2015 | Owned | NULL as a state (FX_H27-28) |
| SRC-65 | CBOE VIX family (owned), oil, gold | B | Risk, commodities | MKT | 2015 | Owned | |
| SRC-66 | MNQ 1-minute (Databento) | B | Equity futures | MKT | **2020** (none for 2015-19) | Owned | Equity input from 2020 only |
| SRC-67 | **GDELT 2.0** events and mentions | C | News, 15-minute files | FP (each file timestamped; from **2015-02-18**) | 2015 | AUTO | 200 |
| SRC-68 | Dukascopy crosses (EURJPY etc.) | B | Real cross prices and spreads | MKT | 2015 | AUTO | 200 (tick file for EURJPY 2015) |
| SRC-69 | FXCM 1-minute bid/ask (second source) | — | Validation prices | MKT | 2015 (to check depth) | AUTO | Owned 2020 EURUSD/USDJPY |

## Owner decisions needed

1. **Japan e-Stat API** (SRC-30) needs a free application ID registered with personal details. Alternative: parse the dated release pages instead.
2. **Forex Factory** (SRC-61): **decided 2026-11-18, not permitted by its terms; not collected.** Non-US consensus is DATA-LIMITED unless an official or licensed source is found.
3. **investing.com:** the owned US file is used (with verification). New collection follows the same rule as Forex Factory.
