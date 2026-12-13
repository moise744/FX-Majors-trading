# Phase 0: data inventory and quality (RESEARCH_RULES.md v4 §18, §21), 2026-10-07

## Price data (owned)
- **Pairs:** Dukascopy 1-minute **bid** bars with a bid/ask **spread** column, for the 7 USD majors (EURUSD, GBPUSD, USDJPY, USDCHF, USDCAD, AUDUSD, NZDUSD), **2015-2025**, 77 files, 3.3 GB (`downloader/data/processed/`).
- **Broker-quote caveat:** these are Dukascopy quotes, not exchange data.
- **Crosses:** none on disk; they are synthesised from USD legs for research only. Their cost is the real cross spread, to be measured.
- **Raw files 2025-2026** exist for EURUSD, GBPUSD, USDJPY, USDCAD and EURGBP in `../MNQ-Futures-trading/xauusd-dukascopy-downloader/data/raw/`. **2026 = sealed set V3: not compiled, not computed on.**

## Quality checks (`scripts/fxf_phase0_data_quality.py` -> `reports/phase0/*.csv`)
| Check | Result |
|---|---|
| Duplicate timestamps | 0 |
| Gaps > 5 min inside the trading week | about 52 per pair-year = the weekly close only; the longest is the year-end holiday (6 days). No intra-week holes |
| Flat (stale) minutes | 1-4% on most pairs; USDCHF 3-8%; highest in 2021 |
| Zero/negative spreads | ≤ 0.01% of bars |
| Median spread (pips) | EURUSD 0.2-0.5, USDJPY 0.3-0.7, GBPUSD 0.8-1.1, AUDUSD 0.9-1.2, USDCHF 0.9-1.6, NZDUSD 0.9-1.4, USDCAD 0.9-1.4; wider in 2022 |
| Spread by hour | Flat through the day; **17:00 New York rollover is 3-10x wider** (EURUSD 2.8, GBPUSD 6.3, USDCHF 7.2 pips), so avoid trading through rollover |

**Cost implication:** Dukascopy spreads are tighter than a small retail account will usually get. The v4 §16 default round-trip costs (EURUSD 1.0 pip up to NZDUSD 1.8) stay as the working assumption. The measured spread is the best case, the default the base case, and the stressed case adds 1-5 pips around releases. A real broker spread table replaces these when the owner chooses a broker.

## Point-in-time tools
- `engine/pit.py` was ported from the MNQ project with its tests.
- New: `release_first_known()`, which handles releases stated in the publisher's local clock with each country's own daylight-saving rules.
- `tests/test_point_in_time.py`: **8 passed**; full suite 34 passed, 1 skipped.

## Non-price data already owned (reusable)
- **This repo:** BIS policy rates (daily), BIS REER, ECB reference rates (25 currencies), daily 2-year yields (USD, EUR, GBP, JPY, CAD, CHF, AUD), OECD monthly (to 2024-01), US CPI/NFP release dates.
- **Sibling MNQ repo (early US information, PIT-built):**
  - BLS payroll first prints;
  - ALFRED jobless-claims first prints 2011-2025;
  - Cleveland Fed inflation nowcast;
  - Atlanta Fed GDPNow vintages;
  - an investing.com US calendar 2015-24 (timing only);
  - CFTC COT;
  - FINRA, Treasury TGA/RRP, TreasuryDirect auctions.
- **Sibling MNQ repo (earlier nowcasting program, partial):** German Ifo vintage + release dates; INSEE/ISTAT/CBS/INE confidence; UK ONS Revolut card spending and footfall; Japan customs release calendar; Swiss trade (BAZG); Canada crude exports (CER/EIA).
- **New today:** Japan MoF weekly international securities flows 2005-2026 (`data/flows/mof_weekly_securities.csv`; **revision behaviour unverified**, current-vintage file).

## Gate
**Phase 0 PASSED** for price data and tools. Non-price sources go to Phase 1 for point-in-time verification, source by source.
