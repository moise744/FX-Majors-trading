# Release Maps

Per `RESEARCH_RULES.md` §0.6.6/§0.6.3/§0.6.13. For every major scheduled release: what it measures, why it matters, candidate leading indicators (subject to independent testing before being trusted, §0.6.20), typical publication timing, the operational "stronger/weaker than expected" definition per §0.6.3 (surprise relative to CONSENSUS, per §0.6.12 — never the raw print alone), and known sources of ambiguity per §0.6.13's own "quality of a release" discipline. Timing is stated in the release's own local convention; every actual historical use must still separately verify the exact timestamp and timezone for that specific release, per §0.6.8.

---

## UNITED STATES

### NFP — Employment Situation (nonfarm payrolls)

- **Measures**: net change in nonfarm payroll employment, unemployment rate, labor-force participation rate, average hourly earnings, average weekly hours — published together as one release by the Bureau of Labor Statistics (BLS).
- **Why it matters**: the single most closely-watched monthly US data point for Fed policy expectations, given the Fed's own dual mandate; historically the highest-realized-volatility scheduled US release for most FX pairs.
- **Candidate leading indicators**: ADP National Employment Report (private payrolls, published ~2 days before NFP); initial and continuing jobless claims (weekly, published throughout the reference month); JOLTS job openings/quits/hires (published with a ~5-6 week lag, so JOLTS for month M is genuinely known before NFP for month M+1); ISM Manufacturing and Services employment subcomponents; Challenger Job-Cut announcements (monthly, private-sector layoff-announcement tracker); regional Fed survey employment components; consumer/business confidence survey employment-outlook questions.
- **Typical timing**: first Friday of the month (occasionally second), 08:30 ET, for the prior month's own reference period.
- **"Stronger/weaker than expected" operational definition**: headline payroll change materially above/below the consensus median forecast (not the previous month's own level) — but see the ambiguity note below before treating headline-vs-consensus alone as sufficient.
- **Known ambiguity (§0.6.13)**: a strong headline alongside a rising unemployment rate, weakening average hourly earnings, or a material downward revision to the prior 1-2 months is a well-documented "mixed" outcome the market can react to very differently from a genuinely broad-based beat — any construction using NFP as a target must decide explicitly whether it uses the headline alone or a broader composite, and disclose that choice.

### ADP National Employment Report

- **Measures**: private-sector payroll employment change, from ADP's own payroll-processing data (a genuinely different underlying dataset from BLS's own establishment survey, not a subset of it).
- **Why it matters**: published ~2 days before NFP, positioned in the calendar specifically as an early read — but its own historical correlation with the subsequent NFP print has been inconsistent across different methodology vintages ADP has used, a genuine, testable question rather than an assumed strong leading relationship.
- **Typical timing**: Wednesday before NFP week, 08:15 ET.
- **Ambiguity**: methodology changes over ADP's own history (most notably a 2022 overhaul) mean the ADP-NFP relationship should be tested within a methodology-consistent window, not pooled blindly across a methodology change.

### Initial & Continuing Jobless Claims

- **Measures**: weekly new and continuing unemployment-insurance claims, Department of Labor.
- **Why it matters**: the highest-frequency (weekly) genuine primary-source US labor-market data point, making it a natural evidence-accumulation input between NFP releases.
- **Typical timing**: every Thursday, 08:30 ET, for the prior week.
- **Ambiguity**: holiday weeks and seasonal-adjustment factors around year-end/summer can produce noisy single-week readings; a multi-week trend is generally more informative than any single week in isolation.

### JOLTS (Job Openings and Labor Turnover Survey)

- **Measures**: job openings, hires, quits, layoffs/discharges — BLS.
- **Why it matters**: the Fed has explicitly referenced the job-openings-to-unemployed-persons ratio as a labor-market-tightness gauge in its own communication at various points, giving JOLTS a genuine, citable policy-relevance channel beyond a generic "more data is good" argument.
- **Typical timing**: published with an approximately 5-6 week lag (i.e. month M's JOLTS data is released roughly 5-6 weeks after month M ends) — this lag must be respected exactly per §0.6.8, since it means JOLTS for month M becomes usable evidence only after month M+1's own NFP may already be approaching.

### US CPI (Consumer Price Index)

- **Measures**: headline CPI, core CPI (ex food and energy), and detailed sub-components (shelter, medical care, used vehicles, etc.) — BLS.
- **Why it matters**: the most closely-watched monthly US inflation print for market-implied Fed-policy repricing, even though the Fed's own explicitly-stated preferred gauge is PCE, not CPI (CPI is released earlier in the month and with less revision history, giving it an earlier-information advantage market participants have historically used as a PCE proxy).
- **Candidate leading indicators**: shelter/rent components tend to lag private real-time rent indices by several months (a well-documented, testable lead-lag relationship using private housing-price/rent data, not yet held in this environment); gasoline-price futures/spot moves as a leading indicator for the energy component; ISM prices-paid subcomponents.
- **Typical timing**: mid-month (varies slightly year to year), 08:30 ET, for the prior month.
- **"Stronger/weaker" operational definition**: for CPI specifically, "stronger" conventionally means hotter-than-expected inflation (a print above consensus) — but per §0.6.4, this is a "surprise direction," not automatically a currency-strength direction, since a hot CPI print's own currency implication depends on whether it raises or lowers expected policy easing, itself state-dependent on where the Fed's own reaction function currently sits.
- **Ambiguity**: shelter/owners'-equivalent-rent methodology is a standing source of headline-vs-"true"-inflation debate; core-vs-headline divergence (e.g. driven by a one-off energy shock) requires the same four-layer discipline (§0.6.4) applied carefully.

### US PCE / Core PCE (Personal Consumption Expenditures price index)

- **Measures**: the Fed's own explicitly-stated preferred inflation gauge, published by the Bureau of Economic Analysis (BEA) as part of the broader Personal Income and Outlays release.
- **Why it matters**: because CPI is released earlier in the same month and shares substantial underlying data with PCE, PCE's own headline number is frequently largely anticipated by the time it is released — a genuine, testable "already priced by CPI" hypothesis (§0.6.30's own (2b) outcome-B/C taxonomy is directly applicable here).
- **Typical timing**: released alongside Personal Income and Outlays, generally late in the month, 08:30 ET.

### US GDP (Gross Domestic Product)

- **Measures**: quarterly real GDP growth (advance, second, and third estimates for the same quarter, released roughly a month apart each) — BEA.
- **Why it matters**: the single broadest US growth gauge, though its own quarterly (not monthly) frequency and multiple-estimate revision cycle make it a lower-frequency, higher-lag input than the monthly releases above; the GDPNow-style real-time nowcast trackers (e.g. the Atlanta Fed's own published GDPNow estimate, a genuine primary-source leading indicator updated continuously through the quarter) are a candidate way to get earlier, evidence-accumulating information ahead of the official advance estimate.
- **Typical timing**: advance estimate ~4 weeks after quarter-end, 08:30 ET.

### US Retail Sales

- **Measures**: total and "control group" (ex autos, gasoline, building materials, food services) retail sales — Census Bureau.
- **Why it matters**: a primary monthly consumption gauge; the control-group measure specifically feeds into GDP's own consumption component and is often the more closely-watched sub-figure by market participants than the unadjusted headline.
- **Typical timing**: mid-month, 08:30 ET, for the prior month.

### ISM Manufacturing PMI / ISM Services PMI

- **Measures**: diffusion-index survey of purchasing managers, with sub-components covering new orders, production, employment, prices paid, and (services) business activity — Institute for Supply Management, a private trade association, not a government agency (still Tier 1 here since it is the genuine primary publisher of its own survey, distinct from a journalist reporting on it).
- **Why it matters**: 50 is the expansion/contraction threshold by construction; released earlier in the month than most official government data, giving it a genuine timing advantage as a leading gauge of the broader monthly data set; the employment subcomponent is a candidate NFP leading indicator (see NFP above), and prices-paid is a candidate CPI leading indicator.
- **Typical timing**: Manufacturing PMI on the first business day of the month, 10:00 ET; Services PMI a few business days later.

### FOMC Rate Decision

- **Measures**: the federal funds target range decision, accompanying statement, (at 4 of 8 meetings/year) the Summary of Economic Projections and "dot plot," and the Chair's press conference.
- **Why it matters**: the single most FX-relevant scheduled US event by construction, since it is the direct policy-rate decision itself rather than an input to a future decision.
- **Typical timing**: 8 scheduled meetings/year, decision at 14:00 ET, press conference at 14:30 ET; minutes released 3 weeks later.
- **Ambiguity**: the rate decision itself is frequently close to fully anticipated by the market (a genuine "outcome B, already priced" candidate per §0.6.20's own taxonomy) — the Chair's own press-conference tone, and any dot-plot shift, are frequently the larger source of the actual FX reaction, not the headline decision.

---

## EUROZONE (EUR)

### Eurozone HICP (flash and final)

- **Measures**: Harmonised Index of Consumer Prices, flash estimate (early, less-detailed) and final estimate (roughly 2-3 weeks later, with full component detail) — Eurostat, aggregating national statistical agencies' own data.
- **Candidate leading indicators**: German (and other large member states') own national CPI prints, typically released 1-2 days before the Eurozone-wide flash estimate — a genuine, testable leading-indicator relationship given Germany's own outsized GDP weight.
- **Typical timing**: flash estimate typically end of month/early following month; final estimate ~2-3 weeks later.

### Eurozone/Germany Composite, Manufacturing, and Services PMI (S&P Global)

- **Measures**: the Eurozone equivalent of ISM, published in a "flash" (partial-month, mid-month) and "final" (full-month) form.
- **Why it matters**: the flash estimate's own earlier timing relative to the final estimate is itself a leading-indicator relationship worth testing explicitly.
- **Typical timing**: flash ~mid-month, final ~first business day of the following month.

### ECB Rate Decision

- **Measures**: the ECB's own key policy rates (deposit facility rate is the operative one under the current framework), accompanying statement, quarterly staff macroeconomic projections, and President's press conference.
- **Typical timing**: 8 scheduled meetings/year; "Account" of the meeting (ECB's minutes-equivalent) ~4 weeks later.
- **Ambiguity**: the ECB's own reaction function must weigh member-state divergence, not only a bloc-wide average (CURRENCY_MAPS.md's own EUR entry) — a headline Eurozone print can mask genuinely different national pictures relevant to the Governing Council's own internal debate.

---

## UNITED KINGDOM (GBP)

### UK Labour Market Report

- **Measures**: ILO unemployment rate, employment change, average weekly earnings (including and excluding bonuses) — Office for National Statistics (ONS).
- **Ambiguity**: the ONS has documented periodic Labour Force Survey response-rate/methodology issues that have at times reduced market confidence in the headline unemployment figure specifically — worth checking the ONS's own current data-quality notices before treating a given historical print as fully reliable.
- **Typical timing**: monthly, ~08:00 UK time (Bank Holiday-adjusted).

### UK CPI

- **Measures**: headline and core CPI, CPIH (a variant including owner-occupiers' housing costs) — ONS.
- **Typical timing**: monthly, ~08:00 UK time.

### UK GDP (monthly)

- **Measures**: monthly (not merely quarterly) GDP estimate — a UK-specific feature most other majors in this map do not share, giving genuinely higher-frequency growth information for GBP specifically.
- **Typical timing**: monthly, ~2 months after the reference month, ~07:00 UK time.

### BoE Rate Decision

- **Measures**: Bank Rate decision, Monetary Policy Report (quarterly), and — a UK-specific timing feature — minutes released the SAME DAY as the rate decision (unlike the FOMC's own multi-week minutes lag), giving immediate visibility into the MPC's own vote split.
- **Typical timing**: 8 scheduled meetings/year, ~12:00 UK time.

---

## JAPAN (JPY)

### Japan CPI (national and Tokyo)

- **Measures**: national CPI (monthly) and the Tokyo-area CPI (released ~3 weeks ahead of the national figure for the same reference month) — a genuine, testable, well-known leading-indicator relationship specific to Japan (Tokyo CPI as an early read on national CPI).
- **Candidate metric**: BOJ's own preferred core-core measure (ex fresh food and energy).

### Tankan Survey

- **Measures**: BOJ's own quarterly survey of business sentiment/conditions across large and small manufacturers and non-manufacturers — a genuinely primary-source (BOJ-published) leading indicator, not a third-party survey the BOJ merely watches.
- **Typical timing**: quarterly, ~1 week into the first month of each quarter.

### Shunto Wage Negotiations

- **Measures**: the outcome of Japan's own annual spring wage-negotiation round between major unions and employers.
- **Why it matters**: the BOJ has explicitly cited wage growth as central to its own "virtuous cycle" policy narrative — the shunto outcome (typically becoming clear through March-April) is a genuinely calendar-specific, high-relevance JPY input with no close analogue among the other currencies in this map.

### BOJ Rate Decision

- **Measures**: policy-rate decision (post-2024 normalization, no longer yield-curve control or negative rates by default, though this framework itself should be reconfirmed as current before use given the pace of change in recent BOJ policy), Outlook Report (quarterly), Governor's press conference.
- **Typical timing**: 8 scheduled meetings/year.
- **Ambiguity/special note**: JPY moves around BOJ meetings must be interpreted alongside standing intervention risk (CURRENCY_MAPS.md's own JPY entry) — a large JPY move around or after a BOJ meeting may reflect genuine policy surprise, a carry-trade-driven reaction to the wider global rate backdrop, or (occasionally) actual or rumored MOF/BOJ intervention, and these three explanations require genuinely different follow-up research, not automatic attribution to whichever is most convenient.

---

## CANADA (CAD)

### Canada Labour Force Survey

- **Measures**: employment change, unemployment rate — Statistics Canada.
- **Typical timing**: first Friday of the month (frequently the same day as US NFP), 08:30 ET — a genuine, deliberate cross-currency comparison opportunity given the shared release timing.

### Canada CPI

- **Measures**: headline CPI plus the Bank of Canada's own preferred "trim" and "median" core measures.
- **Typical timing**: monthly, 08:30 ET.

### BoC Rate Decision

- **Measures**: policy-rate decision, Monetary Policy Report (published at 4 of 8 meetings/year), post-meeting press conference.
- **Typical timing**: 8 scheduled meetings/year.

---

## AUSTRALIA (AUD)

### Australia Employment Report

- **Measures**: employment change, unemployment rate — Australian Bureau of Statistics (ABS).
- **Typical timing**: monthly, ~11:30 AEST/AEDT.

### Australia CPI

- **Measures**: headline CPI, historically quarterly, now supplemented by a more frequent monthly indicator series (confirm current ABS publication schedule before use, since this has evolved in recent years).

### RBA Rate Decision

- **Measures**: cash rate target decision, post-meeting statement, quarterly Statement on Monetary Policy.
- **Typical timing**: confirm current meeting cadence before use (has changed historically) — meetings have moved toward roughly 8/year in recent governance reviews, down from a historically higher cadence; verify against the RBA's own current published schedule rather than assuming either figure.

---

## NEW ZEALAND (NZD)

### New Zealand CPI

- **Measures**: headline CPI — Stats NZ, quarterly (not monthly), a genuinely lower-frequency cadence than most currencies in this map.

### New Zealand Employment (Household Labour Force Survey)

- **Measures**: employment change, unemployment rate — Stats NZ, quarterly.

### Global Dairy Trade (GDT) Auction

- **Measures**: a fortnightly international dairy-commodity auction price index — a genuinely NZ-specific, primary-source leading indicator given dairy's own outsized share of New Zealand's export base, with no close analogue among the other currencies in this map.

### RBNZ Rate Decision

- **Measures**: Official Cash Rate decision, Monetary Policy Statement.
- **Typical timing**: confirm current meeting cadence and the currently-legislated mandate (has changed historically, most notably the 2018 addition of an explicit employment objective alongside price stability) before use.

---

## Standing notes across all releases

- **Every timing, cadence, and mandate detail above should be spot-checked against the relevant institution's own current published calendar/framework before being relied on for an actual historical test** — central banks periodically change meeting frequency (RBA, RBNZ), statistical agencies periodically change survey methodology (ADP, UK Labour Force Survey, Australia CPI), and mandates are periodically restated (Fed's 2020 average-inflation-targeting framework, RBNZ's 2018 dual mandate) — this map reflects understanding as of 2026-09-13 and is not assumed permanently current.
- **None of the leading indicators named above (ADP, jobless claims, JOLTS, ISM components, Tokyo CPI, Tankan, GDT auction, and the rest) have yet been independently tested for genuine predictive content under this program** (§0.6.6's own explicit requirement) — being named here as a candidate is not itself evidence it works; each must clear its own Phase 1 validation (§0.6.20/§0.6.21) before being trusted.
