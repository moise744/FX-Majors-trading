# Currency Information Maps

Per `RESEARCH_RULES.md` §0.6.5. Static/slow-changing structural reference — what drives each currency and why. This is NOT the evidence ledger (`EVIDENCE_FRAMEWORK.md`/`evidence_ledger.csv`, which carries the day-to-day dynamic content) and NOT a forecast — it is the map of *what to watch* for each currency, refined as research proceeds. Categories below are a reasoned starting structure per §0.6.5's own instruction ("categories should be discovered and refined through actual research, not treated as a permanently fixed checklist"), not a claim that this is the final or complete list.

Each currency map covers: **major economic drivers** (what moves the domestic economic picture); **central bank / policy framework** (who sets policy, how, and on what reaction function); **commodity exposure** (§0.6.15 candidate relationships, not assumed); **risk-sentiment exposure** (§0.6.14 candidate regime sensitivity, not assumed); **geopolitical exposure**; and a **synthesis** of why this currency's own moves are FX-relevant beyond the domestic picture alone.

---

## USD (US Dollar)

**Major economic drivers**: labor market (nonfarm payrolls, unemployment rate, participation rate, average hourly earnings); inflation (CPI, core CPI, PCE, core PCE — the Fed's own preferred gauge); growth (GDP, GDPNow-style nowcasts); consumption (retail sales, personal consumption expenditures); manufacturing and services (ISM Manufacturing PMI, ISM Services PMI, regional Fed surveys — Philly Fed, Empire State, Richmond Fed); housing (housing starts, building permits, existing/new home sales, mortgage applications); financial conditions (Chicago Fed National Financial Conditions Index, credit spreads); fiscal conditions (federal deficit, debt-ceiling episodes, government-shutdown risk).

**Central bank / policy framework**: Federal Reserve (FOMC), 8 scheduled meetings/year, dual mandate (maximum employment + price stability, informally a ~2% average inflation target since the 2020 flexible-average-inflation-targeting framework). Key communication: post-meeting statement, Chair press conference, the Summary of Economic Projections and "dot plot" (quarterly), FOMC minutes (3 weeks after each meeting), and individual Fed officials' own public speeches (many are voting or non-voting regional presidents whose remarks still move rate expectations). Market-implied policy-path proxies: CME FedWatch-style fed-funds-futures-implied probabilities (a genuine market-implied expectation candidate for §0.6.16, not yet held in this environment's own data).

**Commodity exposure**: not a commodity currency in the traditional sense, but oil-price shocks feed into US CPI (energy component) and can move Fed policy expectations indirectly.

**Risk-sentiment exposure**: USD is this program's own reference safe-haven/funding currency for most other pairs — the classic "risk-off → USD strength" account (via safe-haven demand and carry-trade unwinds funding back into USD) is already the mechanism this program tested at FX_H30 (VIX level, NULL discrimination) and FX_H35 (VIX term structure, NULL) — real but evidently not simply captured by either construction tried so far.

**Geopolitical exposure**: reserve-currency status itself is a standing structural factor (global dollar demand for trade invoicing and reserves); US fiscal/political developments (debt ceiling, government shutdowns, election cycles) are USD-specific geopolitical risk factors with no direct analogue in most other currencies below.

**Synthesis**: USD is the common leg in every pair this program trades (EUR/USD, GBP/USD, and any future major added per RESEARCH_RULES.md §1) — a genuine USD-wide macro shift (e.g. a hawkish repricing of the Fed's own path) should, in principle, show up across multiple USD pairs simultaneously, distinguishing a true USD move from a pair-specific one (§0.6.24's own decomposition discipline; also the direct motivation behind FX_H36's already-tested cross-pair volatility-spillover screen).

---

## EUR (Euro)

**Major economic drivers**: labor market (Eurozone unemployment rate — a lagging, sub-yearly-updated series relative to the US); inflation (Eurozone HICP flash and final, core HICP — the ECB's own primary target variable, 2% symmetric target since the 2021 strategy review); growth (Eurozone GDP, though released later and less frequently market-moving than the US equivalent); the German-specific indicators that often lead the broader Eurozone picture (ZEW Economic Sentiment, Ifo Business Climate, German manufacturing PMI) given Germany's own outsized share of Eurozone GDP; composite/manufacturing/services PMIs (S&P Global Eurozone/Germany/France Flash and Final); retail sales; industrial production.

**Central bank / policy framework**: European Central Bank (ECB Governing Council), 8 scheduled monetary-policy meetings/year, price-stability mandate (2% symmetric HICP target). Key communication: post-meeting statement, President's press conference, the ECB's own quarterly staff macroeconomic projections, and the "Account" of each meeting (the ECB's own equivalent of FOMC minutes, released ~4 weeks later). A structural complication unique to the Eurozone: it is a currency union of multiple sovereign economies with differing fiscal positions — a policy decision balances a bloc-wide average against member-state divergence (e.g. periphery vs. core spread dynamics), a genuinely distinct reaction-function complexity with no US analogue.

**Commodity exposure**: the Eurozone is a large net energy importer — an oil/gas price shock (the 2022 post-invasion energy-price shock is the standing real-world example) is a genuine, disclosed EUR-relevant channel, distinct from a commodity-EXPORTER relationship (contrast CAD/AUD/NZD below).

**Risk-sentiment exposure**: candidate for a "risk-on" beneficiary in some regimes (a growth-sensitive, non-safe-haven currency), but this is explicitly a hypothesis to test, not an assumed rule (§0.6.14) — the Eurozone's own energy-import exposure means an energy-driven risk-off shock could plausibly hurt EUR specifically via a different channel (terms-of-trade) than a generic global risk-off would predict.

**Geopolitical exposure**: EU-level political developments (elections in major member states, EU fiscal-rule negotiations, enlargement/exit risk); the war in Ukraine and its own energy/security spillovers as a standing, EUR-specific geopolitical risk factor.

**Synthesis**: the disclosed data gap already flagged at RESEARCH_RULES.md §108 — no Eurozone sovereign-yield series exists in either this project or the sibling MNQ project's own corpus — blocks a genuine EUR-side leg of any US-EUR rate-differential construction; any such test currently must be labeled as a USD-side-only proxy (§108's own explicit caution, unchanged).

---

## GBP (British Pound)

**Major economic drivers**: labor market (ILO unemployment rate, employment change, average weekly earnings — published by the ONS, notable for periodic methodology/response-rate issues that have at times reduced the market's own confidence in headline labor prints); inflation (UK CPI, core CPI — the Bank of England's own 2% target); growth (UK GDP, released monthly — a UK-specific feature most other majors below do not share, since most publish GDP only quarterly); retail sales; PMI (S&P Global/CIPS UK Manufacturing and Services PMI).

**Central bank / policy framework**: Bank of England (Monetary Policy Committee), 8 scheduled meetings/year, 2% CPI target with an explicit remit letter from HM Treasury (a UK-specific institutional feature — the BoE's own mandate is periodically restated by the government, unlike the Fed's or ECB's own self-contained legal mandates). Key communication: Monetary Policy Report (quarterly, replacing the old Inflation Report), post-meeting minutes released same-day as the rate decision (a UK-specific timing feature — unlike the Fed's own multi-week minutes lag), and Governor/MPC-member speeches and Treasury Select Committee testimony.

**Commodity exposure**: not primarily a commodity currency, though North Sea oil/gas has historical relevance; UK energy-import dependence is a genuine, if smaller-than-EUR, channel.

**Risk-sentiment exposure**: candidate risk-sensitive currency given London's own role as a global financial center — a genuine hypothesis, not an assumed rule.

**Geopolitical exposure**: post-Brexit UK-EU trade-relationship developments remain a standing, GBP-specific geopolitical factor with no analogue for any other currency in this map; UK-specific political/fiscal developments (budget events, leadership changes) have produced outsized GBP moves historically (the 2022 mini-budget/gilt-market episode is the standing real-world example).

**Synthesis**: like EUR, GBP has no sovereign-yield series in this project's own data (RESEARCH_RULES.md §108's disclosed gap) — a genuine BoE-vs-Fed policy-differential construction currently requires an external UK-gilt-yield source not yet acquired.

---

## JPY (Japanese Yen)

**Major economic drivers**: inflation (Japan CPI, core-core CPI — the BOJ's own preferred measure excluding fresh food and energy); wages (shunto spring wage negotiations — a structurally important, calendar-specific event for BOJ policy given the BOJ's own explicit "wage-price virtuous cycle" framing); growth (Japan GDP); Tankan survey (BOJ's own quarterly business-sentiment survey, a genuinely primary-source, BOJ-published leading indicator); trade balance (Japan's own current-account and trade dynamics, historically JPY-relevant given Japan's own external-surplus structure).

**Central bank / policy framework**: Bank of Japan (Policy Board), 8 scheduled meetings/year. Structurally distinct reaction function from every other currency in this map: after ending negative interest rates and yield-curve control in 2024, the BOJ remains, as of this writing, the most dovish major-economy central bank by a wide margin — the market-relevant question is less "will the BOJ hike" in the FOMC/ECB sense and more "how fast will the BOJ normalize away from decades of ultra-easy policy," making JPY uniquely sensitive to the US-JPY (and other-country-JPY) RATE-DIFFERENTIAL specifically, since JPY's own carry-funding-currency status depends on that gap, not on JPY's own absolute rate level alone.

**Commodity exposure**: Japan is a large net energy importer with essentially no domestic fossil-fuel production — an oil/gas price shock is a genuine, disclosed JPY-negative (terms-of-trade) channel, distinct from EUR's own smaller version of the same exposure.

**Risk-sentiment exposure**: JPY's own single most well-documented FX property — the classic global carry-trade funding currency (borrow low-yielding JPY, invest in higher-yielding assets elsewhere), meaning a sudden global risk-off/deleveraging episode can trigger a sharp JPY-strengthening carry-unwind even absent any JPY-specific news (the August 2024 carry-unwind episode is the standing real-world example) — this is a genuinely different "safe-haven" mechanism from USD's own (funding-currency unwind vs. safe-haven reserve-currency demand), and must not be conflated with it.

**Geopolitical exposure**: BOJ/Ministry of Finance FX-intervention risk is a JPY-specific standing factor with no equivalent among the freely-floating currencies elsewhere in this map — Japan's own authorities have a documented history of verbal and occasionally actual FX-market intervention at levels judged excessively volatile, a genuinely distinct, policy-driven (not purely macro-data-driven) source of JPY moves that any USD/JPY-specific research must account for separately from the ordinary macro-evidence framework.

**Synthesis**: USD/JPY is the natural pair to prioritize once downloaded (already in progress per this program's own recent work) given JPY's own genuinely distinct mechanism family (carry funding, rate-differential-driven, intervention risk) — none of which meaningfully overlaps with EUR/USD or GBP/USD's own already-tested mechanism space, directly motivating RESEARCH_RULES.md §1's own broadened pair universe.

---

## CHF (Swiss Franc)

**Major economic drivers**: inflation (Swiss CPI — historically low and stable relative to other majors, a standing structural feature of the Swiss economy); growth (Swiss GDP, KOF Economic Barometer — a well-regarded leading-indicator composite specific to Switzerland); trade balance (Switzerland's own large, persistent current-account surplus).

**Central bank / policy framework**: Swiss National Bank (SNB), quarterly monetary-policy assessments (a lower meeting frequency than the Fed/ECB/BoE/BOJ), price-stability mandate (below 2% CPI, broadly). The SNB has a documented history of large, discrete FX-relevant policy actions (the January 2015 removal of the EUR/CHF floor is the standing real-world example of a central-bank action producing an extreme, largely un-forecastable FX move) — a genuine tail-risk consideration for any CHF-involving construction.

**Commodity exposure**: minimal direct commodity-currency relationship; CHF's own gold-reserve history is sometimes cited as a soft link to gold prices, though this is a candidate hypothesis, not an established relationship, and would need independent testing if pursued.

**Risk-sentiment exposure**: CHF's own single most well-documented FX property, alongside JPY — a classic safe-haven currency, with Swiss political/fiscal stability, a strong external balance-sheet position, and a long history of investors seeking CHF exposure during global stress episodes. Distinct mechanism from JPY's own carry-funding-currency story (CHF's own safe-haven demand is closer to USD's own reserve-currency-style flight-to-quality account) — worth testing whether CHF and JPY actually move together during risk-off episodes or reflect genuinely separable mechanisms.

**Geopolitical exposure**: Switzerland's own political neutrality and banking-sector characteristics are structural, slow-moving factors rather than a source of frequent event-driven CHF moves; SNB-specific policy surprises (as in 2015) are the more acute, if rare, geopolitical-adjacent risk.

**Synthesis**: no CHF pair is currently in this project's own downloaded corpus (RESEARCH_RULES.md §1's own initial-priority list does not include CHF explicitly among the two currently-active pairs, though it is in the broader 7-pair supported universe) — a natural future-priority currency specifically because it offers a genuinely distinct safe-haven mechanism from both USD and JPY, worth cross-testing once acquired.

---

## CAD (Canadian Dollar)

**Major economic drivers**: labor market (Statistics Canada's own monthly Labour Force Survey — notably released same-day or adjacent to the US NFP print in many months, creating a natural cross-currency comparison opportunity); inflation (Canada CPI, core measures — the Bank of Canada's own preferred "trim" and "median" core CPI variants); growth (Canada GDP, released monthly — like the UK, a CAD-specific feature most majors do not share); housing (a structurally important driver given Canada's own well-documented housing-market sensitivity to BoC policy).

**Central bank / policy framework**: Bank of Canada (Governing Council), 8 scheduled meetings/year, 1-3% inflation-control target range (2% midpoint). Key communication: Monetary Policy Report (quarterly), post-meeting press conference, and the deliberately-published summary of Governing Council deliberations.

**Commodity exposure**: CAD's own single most well-documented FX property — a genuine oil-linked commodity currency, given Canada's own status as a major crude-oil exporter (particularly via Alberta's oil sands); WTI/Brent crude price moves are a standing, testable CAD-relevant channel (§0.6.15's own explicitly-named candidate relationship), though the strength of this relationship should be tested across regimes rather than assumed constant.

**Risk-sentiment exposure**: candidate "risk-on" commodity-currency beneficiary in a global-growth-supportive regime, and a candidate risk-off casualty when global growth fears dominate — genuinely entangled with the oil-price channel above, since global risk-off episodes frequently also depress oil demand expectations, making it a research question whether CAD's own risk-sentiment sensitivity is separable from its oil-price sensitivity at all (§0.6.24's own decomposition discipline is especially relevant here).

**Geopolitical exposure**: US-Canada trade-policy developments (given the deep US-Canada trade relationship and periodic tariff/trade-negotiation episodes) are a CAD-specific factor; OPEC+ production decisions are a genuine, if indirect, geopolitical channel via the oil-price link above.

**Synthesis**: CAD/USD (or USD/CAD) is a natural candidate pair for testing whether the oil-price channel adds genuine incremental information beyond what a pure USD-side or general-risk-sentiment framework would already capture.

---

## AUD (Australian Dollar)

**Major economic drivers**: labor market (Australian Bureau of Statistics monthly employment report); inflation (Australia CPI — historically published quarterly until relatively recently, now with a more frequent monthly indicator series alongside the quarterly headline, a genuinely distinct publication-timing consideration relative to every other currency in this map); growth (Australia GDP, quarterly); wages (Wage Price Index).

**Central bank / policy framework**: Reserve Bank of Australia (RBA Board), historically 11 scheduled meetings/year (a materially higher cadence than the 8-meeting standard elsewhere in this map, worth confirming current cadence before use given periodic RBA governance-review changes to meeting frequency), 2-3% inflation target range.

**Commodity exposure**: a genuine, well-documented commodities/China-proxy currency — Australia's own terms of trade are heavily influenced by iron ore, coal, and broader industrial-commodity exports, with China as Australia's own largest trading partner; AUD is therefore a candidate proxy for global-growth and China-specific-growth sentiment specifically, a genuinely different channel from CAD's own oil-specific exposure (§0.6.15's own explicit candidate relationship, to be tested rather than assumed).

**Risk-sentiment exposure**: one of the most commonly-cited "risk-on" beneficiary currencies in market commentary — precisely the kind of received wisdom §0.6.14 requires testing rather than accepting on reputation alone, especially given how entangled it already is with the commodity/China-growth channel above.

**Geopolitical exposure**: China-Australia trade-relationship developments (a period of documented trade friction in recent years) are an AUD-specific factor; broader Asia-Pacific geopolitical developments given Australia's own regional exposure.

**Synthesis**: AUD is the clearest candidate in this map for testing whether a genuine "global growth/China-sentiment" evidence stream (distinct from pure domestic-Australia macro data) adds predictive value — a natural test of §0.6.24's own domestic-vs-external decomposition discipline.

---

## NZD (New Zealand Dollar)

**Major economic drivers**: labor market (Stats NZ quarterly Household Labour Force Survey — quarterly, not monthly, a genuinely lower-frequency cadence than most other currencies in this map); inflation (New Zealand CPI, also quarterly); growth (New Zealand GDP, quarterly); dairy-auction results (Global Dairy Trade auction, a New Zealand-specific, genuinely primary-source leading indicator given dairy's own outsized share of NZ exports).

**Central bank / policy framework**: Reserve Bank of New Zealand (Monetary Policy Committee), meeting cadence has varied historically (worth confirming current schedule before use), inflation target range (1-3%, historically), with an explicit dual mandate (price stability and maximum sustainable employment) added in recent years — worth confirming the currently-legislated mandate before relying on an assumed reaction function.

**Commodity exposure**: a genuine agricultural/dairy-commodity currency, distinct from CAD's oil exposure and AUD's industrial-metals/China exposure — the Global Dairy Trade auction result is a uniquely NZ-specific, testable leading indicator with no close analogue elsewhere in this map.

**Risk-sentiment exposure**: often grouped with AUD as a "risk-on" commodity-bloc currency in market commentary, again a candidate to test rather than assume, and worth testing whether NZD and AUD actually behave as a single "Antipodean" factor or as genuinely separable currencies once dairy-specific and China-specific channels are disentangled.

**Geopolitical exposure**: global-growth and China-trade developments (New Zealand's own significant trade exposure to China, alongside Australia); relatively limited NZ-specific geopolitical risk beyond broader regional developments.

**Synthesis**: NZD is the natural pair-test for whether AUD and NZD's own frequently-assumed co-movement is a real, separable-mechanism relationship or largely one shared "Antipodean/commodity-bloc" factor — directly analogous in spirit to this program's own already-tested EUR/USD-vs-GBP/USD cross-pair questions (FX_H19, FX_H36).

---

## Cross-currency notes

- **No sovereign-yield series exists for EUR, GBP, JPY, CHF, CAD, AUD, or NZD anywhere in this project's own data or the sibling MNQ/XAU-USD program's own corpus** (RESEARCH_RULES.md §108's disclosed gap, unchanged as of this writing) — every genuine rate-DIFFERENTIAL construction under this program is currently blocked pending a fresh, disclosed acquisition of at least one non-USD sovereign-yield series; until then, US-side rate data (DGS10/DGS2/DFII10) can only support a USD-side-only proxy framing, never a true differential.
- **Meeting cadences, mandate wording, and even the exact preferred core-inflation measure change over time** for every central bank above (e.g. RBA meeting frequency, RBNZ's own mandate, the Fed's own average-inflation-targeting framework adopted in 2020) — this map states the framework as understood at the time of writing (2026-09-13) and should be spot-checked against each central bank's own current published mandate before being relied on for a live Phase 1 assessment, not assumed permanently fixed.
