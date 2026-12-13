# Source Registry

Per `RESEARCH_RULES.md` §0.6.7. Concrete, named sources by tier, for every currency/release named in `CURRENCY_MAPS.md`/`RELEASE_MAPS.md`. **Disclosure**: URLs and institutional names below are stated from established public knowledge of official statistical-agency and central-bank web presences (RESEARCH_RULES.md §106.1, an established-fact claim) — this is a starting registry, not individually re-verified via a live fetch for every entry in this first pass. Before this registry is used for an actual Phase 1 data-collection run, each source actually used should be spot-checked reachable and current (a cheap, one-time check per source).

## Tier 1 — Primary sources

### United States
| Institution | Publishes | URL (official) |
|---|---|---|
| Bureau of Labor Statistics (BLS) | NFP/Employment Situation, CPI, JOLTS | bls.gov |
| ADP Research Institute | ADP National Employment Report | adpemploymentreport.com / adpresearch.com |
| US Department of Labor | Weekly jobless claims | dol.gov (Employment and Training Administration) |
| Bureau of Economic Analysis (BEA) | GDP, PCE / Personal Income and Outlays | bea.gov |
| US Census Bureau | Retail Sales, Housing Starts, Durable Goods | census.gov |
| Institute for Supply Management (ISM) | ISM Manufacturing/Services PMI | ismworld.org |
| Federal Reserve Board / FOMC | Rate decisions, statements, SEP/dot plot, minutes | federalreserve.gov |
| Federal Reserve Bank of Atlanta | GDPNow real-time GDP tracker | atlantafed.org (GDPNow) |
| Regional Federal Reserve Banks | Regional manufacturing surveys (Philly Fed, Empire State/NY Fed, Richmond Fed) | philadelphiafed.org, newyorkfed.org, richmondfed.org |
| Challenger, Gray & Christmas | Challenger Job-Cut Report | challengergray.com |

### Eurozone
| Institution | Publishes | URL |
|---|---|---|
| Eurostat | Eurozone HICP, GDP, unemployment | ec.europa.eu/eurostat |
| European Central Bank (ECB) | Rate decisions, statements, staff projections, Account (minutes) | ecb.europa.eu |
| Deutsche Bundesbank / Destatis | German national CPI, Ifo-adjacent commentary | destatis.de, bundesbank.de |
| ZEW (Centre for European Economic Research) | ZEW Economic Sentiment | zew.de |
| Ifo Institute | Ifo Business Climate | ifo.de |
| S&P Global (formerly IHS Markit) | Eurozone/Germany/France flash and final PMI | pmi.spglobal.com |

### United Kingdom
| Institution | Publishes | URL |
|---|---|---|
| Office for National Statistics (ONS) | Labour market report, CPI, monthly GDP, retail sales | ons.gov.uk |
| Bank of England (BoE) | Rate decisions, Monetary Policy Report, minutes | bankofengland.co.uk |
| S&P Global / CIPS | UK Manufacturing/Services PMI | pmi.spglobal.com |

### Japan
| Institution | Publishes | URL |
|---|---|---|
| Statistics Bureau of Japan | National and Tokyo CPI | stat.go.jp |
| Bank of Japan (BOJ) | Rate decisions, Outlook Report, Tankan survey | boj.or.jp |
| Cabinet Office, Government of Japan | GDP | cao.go.jp |
| Ministry of Finance (MOF) | FX intervention actions/communication | mof.go.jp |

### Canada
| Institution | Publishes | URL |
|---|---|---|
| Statistics Canada | Labour Force Survey, CPI, GDP | statcan.gc.ca |
| Bank of Canada (BoC) | Rate decisions, Monetary Policy Report | bankofcanada.ca |

### Australia
| Institution | Publishes | URL |
|---|---|---|
| Australian Bureau of Statistics (ABS) | Employment report, CPI, GDP | abs.gov.au |
| Reserve Bank of Australia (RBA) | Rate decisions, Statement on Monetary Policy | rba.gov.au |

### New Zealand
| Institution | Publishes | URL |
|---|---|---|
| Stats NZ | CPI, employment, GDP | stats.govt.nz |
| Reserve Bank of New Zealand (RBNZ) | Rate decisions, Monetary Policy Statement | rbnz.govt.nz |
| GlobalDairyTrade | Global Dairy Trade auction results | globaldairytrade.info |

### Cross-currency / global
| Institution | Publishes | URL |
|---|---|---|
| CME Group | Fed-funds-futures-implied rate-path probabilities (a candidate market-implied-expectation source, §0.6.16) | cmegroup.com |
| CBOE | VIX, VXV/VIX3M, GVZ (already held locally via the sibling MNQ program's own corpus, RESEARCH_RULES.md §108) | cboe.com |
| CFTC | Commitments of Traders / Traders in Financial Futures (already held locally, RESEARCH_RULES.md §108) | cftc.gov |
| ICE | US Dollar Index (DXY) (already held locally, RESEARCH_RULES.md §108) | theice.com |
| FRED (Federal Reserve Bank of St. Louis) | Aggregates and redistributes many of the above series (DGS10/DGS2/DFII10, VIXCLS, credit spreads — already held locally, RESEARCH_RULES.md §108); a convenient secondary redistribution point, not itself the originating primary source for series it did not itself produce | fred.stlouisfed.org |

## Tier 2 — high-quality financial journalism

Used to identify developments quickly, interpret data, and discover what the market/economists are currently focused on — never treated as the underlying evidentiary fact itself when the claim is factual (always traced back to, or corroborated against, the Tier 1 source above). Candidates: Reuters, Bloomberg, the Wall Street Journal, the Financial Times, and comparable outlets with a demonstrated record of accurate, promptly-corrected economic reporting. No specific outlet subscription/access has been set up under this program as of this writing — this is a design placeholder pending an actual access decision, not a claim that access already exists.

## Tier 3 — economic calendars

Used strictly for release schedules, consensus figures, previous readings, and stated importance — never as the source of truth for the underlying economic content. Candidates: Forex Factory (forexfactory.com), TradingView's own economic calendar, and Investing.com's own economic calendar. This project's own already-downloaded `data/econ_calendar/{cpi,nfp}_release_dates.csv` files are a genuine, already-verified Tier 3 source for US CPI/NFP scheduled dates specifically (no consensus/surprise values) — no other currency's own release calendar has yet been acquired.

## Tier 4 — X/Twitter and comparable real-time sources

Used as an information-*discovery* mechanism only, per §0.6.7's own explicit caution — never as evidence on its own. Candidate account categories (not a specific curated list, since usefulness must be assessed per §0.6.11 as items are actually encountered): official central-bank accounts (where they exist and are used for genuine communication, not merely a mirror of the press-release page); official statistical-agency accounts; named individual central-bank officials with a documented public-communication role; reputable named economists and financial journalists with a track record of accurately sourcing primary information first. Every item sourced this way must be logged in the evidence ledger (`EVIDENCE_FRAMEWORK.md`) with its own source, verification status, and new-vs-repackaged-vs-opinion classification (§0.6.11) before being weighted as evidence.

## Standing gaps, disclosed (not worked around)

- **No Eurozone, UK, Japanese, Swiss, Canadian, Australian, or New Zealand sovereign-yield series is registered above as already-held data** — RESEARCH_RULES.md §108's own disclosed gap; Eurostat/ONS/BOJ/etc. may publish or reference such series, but none has been independently sourced and acquired for this project as of this writing.
- **No market-implied central-bank-policy-path source (e.g. CME FedWatch-style implied probabilities, or an OIS-curve-implied path for non-US central banks) has been acquired yet** — CME Group is listed above as the candidate US source; no equivalent has been identified yet for the ECB/BoE/BOJ/BoC/RBA/RBNZ.
- **No as-released/vintage-data source has been identified for any series above** — most sources listed publish only the latest, potentially-revised figure by default; a genuine vintage-data source (e.g. a real-time-data-vintage archive, where one exists per series) is a separate, not-yet-completed acquisition task, required before §0.6.8's own vintage-data discipline can be fully honored for any historical Phase 2 reconstruction.
