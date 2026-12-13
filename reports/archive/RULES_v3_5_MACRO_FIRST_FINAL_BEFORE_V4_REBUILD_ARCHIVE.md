# RESEARCH_RULES.md — FX Advanced Edge Discovery Program

**Version:** 3.5
**Status:** Living research instruction set. **Reactivated 2026-09-26 as a MACRO/FUNDAMENTAL-FIRST program (v2.0).** The full v1.20 document (quant-primary) is preserved verbatim at `reports/archive/RULES_v1_20_QUANT_PRIMARY_ARCHIVE.md`; nothing was deleted.
**Active market:** Major FX only. **Mandatory currency universe (none silently dropped): USD, EUR, GBP, JPY, CHF, CAD, AUD, NZD.**
**Architecture (v2.0, owner-directed 2026-09-26): ECONOMIC THEORY → FUNDAMENTAL STATE → RELATIVE CURRENCY STATE → PRICE/REGIME → TECHNICAL EXECUTION → COST/VALIDATION.** Macro-first, not event trading, not headline collection, not indicator-first. Chain: economic theory → fundamental mechanism → measurable variables → point-in-time currency state → relative currency state → price response → trading opportunity → execution/cost validation. See §0.8 (governing) and the deliverables `reports/macro_fundamental/FX_MACRO_MODEL_MAP.md`, `reports/macro_fundamental/FX_FUNDAMENTAL_STATE_SPEC.md`.
**Relationship to the quantitative track:** kept, not erased. FX_H45-H53, the FX_H52 activity-clustering magnitude classifier (remains an active price/regime-layer component, no longer defines the program), all cost-rejected findings, nulls, the validation framework, spread measurements and `reports/RESEARCH_LEDGER.md` remain valid research of record. §0.7.7's 'quantitative, not fundamental' commitment is SUPERSEDED by §0.8 (2026-09-26); §0.6 (macro information program) is REACTIVATED and moved upstream.
**Primary objective:** Determine whether a stable, out-of-sample, cost-surviving, point-in-time fundamental relationship exists between accumulated currency fundamentals (especially relative divergences) and subsequent FX behaviour, with the horizon discovered empirically (no timeframe imposed), and only then layer price/regime and technical execution. The program searches for an edge, NOT for a reason to declare one; a well-documented negative is a valid result.

---

# 0. THE CENTRAL MISSION

The purpose of this research program is to discover whether major FX markets contain **temporary, repeatable, economically exploitable directional imbalances** that can be identified early enough to trade profitably — at whatever holding-period timeframe the research itself determines (§2, updated 2026-09-17: no timeframe is assumed in advance).

The program is NOT designed to:

* collect indicators;
* reproduce popular Forex strategies;
* copy published trading systems;
* blindly test technical-analysis patterns;
* maximize the number of trades;
* maximize historical backtest return;
* search for correlations without a mechanism;
* optimize parameters until something looks profitable;
* force a hypothesis to survive;
* or manufacture an edge from noise.

The objective is:

> **Understand how FX market states evolve, determine when participant incentives create temporary directional asymmetry, identify observable footprints of that asymmetry, and determine whether the resulting movement can be captured profitably after realistic execution costs.**

The final objective is a **selective FX strategy**, not necessarily a high-frequency strategy — and, as of v1.9, not assumed in advance to be intraday, scalping, or swing either. The research itself determines the natural holding period (§2).

A valid edge may occur:

* several times per day;
* once per day;
* several times per week;
* or less frequently.

Frequency is secondary to quality.

---

# 0.5 THE DYNAMIC, MECHANISM-FIRST, DATA-SOURCE-AGNOSTIC PHILOSOPHY (v1.3, 2026-09-13)

**Owner-directed philosophy shift, given directly after reviewing 23+ Discovery-phase FX screens (FX_H1–FX_H26): "we are finding some real market structure, especially volatility/range persistence, but very little robust directional information... I do NOT want us to respond to this by simply generating more OHLC candle patterns... FX is NOT restricted to OHLC-only data... be dynamic and never give up."** This section is binding going forward and does not reopen, alter, or invalidate any already-classified hypothesis (FX_H1–FX_H26 stand exactly as recorded in `reports/RESEARCH_LEDGER.md`).

## 0.5.1 The diagnosis

Twenty-three-plus screens under the pure-OHLC discipline produced a clear, honest pattern: genuine, replicated evidence for **volatility/range persistence** (FX_H5, FX_H17 — magnitude, not direction) and scattered, mostly non-surviving hints of price-location and session-transition effects (FX_H23, FX_H26 — statistically real, decisively REJECTED on cost). Almost nothing has survived as a **robust directional** finding. This is itself informative (Sec 71) — it does not mean no edge exists in FX; it means the OHLC-only data layer has likely been mined close to its own information content for this specific, narrow question, echoing exactly the diagnosis that drove the sibling MNQ/XAU-USD program's own v20.0 data-scope reversal.

## 0.5.2 The redirect: search broadly for information, not just OHLC

FX is not restricted to OHLC-only data. For every research direction, ask first: **"What information could realistically explain why EUR/USD, GBP/USD, or another major pair should have a temporary directional imbalance?"** Candidate sources (not a requirement to use all, not an exhaustive list): bid/ask spread and its dynamics, tick activity/frequency, order-book/depth where obtainable, futures data (CME FX futures — volume, open interest), COT/positioning, interest-rate differentials, Treasury yields, SOFR/OIS/rate expectations, DXY and related dollar instruments, cross-asset relationships (equity indices, other FX pairs, commodities), volatility measures and options-implied information, economic-calendar events and macro releases, central-bank communication, session/liquidity structure, cross-market correlations, public alternative datasets, or any other source that can be justified. Do not assume the best edge comes from the FX spot chart itself — think of FX as a system (rates, USD positioning, equity risk, volatility, futures positioning, macro surprises, liquidity, order flow, cross-asset dislocations) and **search for the mechanism first, then find the data needed to test it.**

## 0.5.3 Mechanism-first, not pattern-first

Do NOT keep testing another candle shape, another moving-average variation, another streak, another breakout threshold, another arbitrary session window, another round-number distance, or another parameter sweep absent a genuine economic or microstructural reason. Ask instead: **"What causes a temporary directional imbalance in FX?"** Example mechanism families (illustrative, not exhaustive, not prescriptive — Sec 80/81's own "search beyond this list" discipline applies identically here): liquidity withdrawal, price discovery around information arrival, cross-market lead/lag, futures/spot transmission, rate-differential repricing, macro surprise vs. consensus, positioning unwind, stop/liquidity cascades, session-specific liquidity asymmetry, volatility-state-dependent continuation/reversal, temporary divergence between related instruments, delayed reaction to information, order-flow imbalance, dealer/institutional hedging effects.

## 0.5.4 Use the strongest existing clues, don't anchor to them

FX_H5 and FX_H17 (short-horizon and daily range persistence) are clues, not finished strategies. Ask: why does this persistence exist, and can the underlying volatility/range STATE interact with another information source to create a genuine directional signal (rather than merely a magnitude one)? For example: does volatility-state change the directional response to price-location, a macro surprise, a cross-asset divergence, a futures/spot divergence, a liquidity condition, a session transition, or a positioning extreme? The goal is a conditional directional mechanism, not another arbitrary filter stacked onto an existing magnitude finding.

## 0.5.5 Search for data before declaring a hypothesis impossible — but do not manufacture data

Before closing a hypothesis as BLOCKED for lack of data, work through: (1) does the dataset exist; (2) is historical data actually available; (3) at what frequency; (4) what is the timestamp quality; (5) what date range does it cover; (6) is it survivorship/look-ahead safe; (7) can it be causally aligned with the FX corpus (correct timezone, correct publish lag); (8) are there licensing/access limitations in this environment; (9) is there an acceptable public proxy; (10) would the resulting test actually answer the mechanism question. If a dataset would need to be newly obtained, state explicitly what is needed and how it would be used — but **dynamic does NOT mean careless.** Never fabricate an unavailable variable, substitute a misleading undocumented proxy, use future or revised information, misuse a publication time, use a release before its own actual timestamp, use information not knowable at the decision point, or assume a centralized FX volume/order-book exists when it doesn't (Sec 23's own broker-specific-volume caveat still applies in full). Every external information source must pass the causal-availability test in Sec 0.5.6 before being used in any test.

## 0.5.6 Information timing — the causal-availability test

For every candidate external variable, ask explicitly: **"Exactly when would a trader have genuinely known this information?"** For macro/positioning data, distinguish event time, official release/publish time, revised value, pre-available consensus, and post-hoc surprise — and use only what was genuinely knowable at that instant (e.g. CFTC COT reports describe Tuesday's own positions but are not published until the following Friday afternoon; that publish lag must be applied, not the report's own "as-of" date). For market-derived data (DXY, rates, cross-asset prices), distinguish observation time from any later revision or backfill. No hindsight, ever — this is the FX-specific restatement of the standing Sec 57 lookahead-control discipline, extended explicitly to non-OHLC sources.

## 0.5.7 Search outside the existing hypothesis library

FX_H1–FX_H26 (and any hypothesis numbered beyond them) are not the universe of possible FX mechanisms. Every few screens, explicitly ask: "what important source of directional information have we not investigated yet?" and prioritize it over a further variant of an already-heavily-sampled family (Sec 83's own "avoid redundant research" discipline, extended).

## 0.5.8 Prefer a plausible causal path over a bare correlation

Prefer: information arrives → participants react asymmetrically → a temporary imbalance develops → price direction becomes conditionally predictable — over: a pattern appears in historical candles → maybe it repeats. The former has an economic/microstructural story (Sec 45's own "name the loser" discipline); the latter is exactly what 23+ OHLC-only screens have already shown tends not to survive validation in this specific corpus.

## 0.5.9 The two-gate standard is unchanged — and the classification vocabulary is refined

Nothing about this philosophy shift lowers the evidentiary bar: development evidence, validation evidence, same sign, causal construction, robustness, adequate sample size, realistic costs, no hidden lookahead, no post-hoc rescue, multiple-testing awareness, and economic plausibility remain fully required (Sec 58–72, Sec 105 unchanged in substance). Do not promote a MARGINAL result to something stronger simply because the research has been difficult. **Sec 105's classification list is extended with one further label**: **REJECTED FOR ECONOMICS** — for a hypothesis that shows a genuine, causally-clean, statistically real directional or magnitude effect but for which no plausible economic or microstructural mechanism can be identified even after deliberate effort (as distinct from plain **REJECTED**, reserved for a hypothesis whose own evidence actively contradicts its own proposed mechanism/direction, per the existing usage at FX_H3/FX_H26). Use REJECTED FOR ECONOMICS sparingly and only after a genuine, documented attempt to name a mechanism has failed — it is not a shortcut around Sec 45.

## 0.5.10 Timeframes: discovery and mechanism identification may use anything

Tick, seconds, 1-minute, 5-minute, 15-minute, hourly, daily, or weekly — whatever makes the mechanism visible. Do not force discovery into 5-minute/1-minute data merely because that has been this program's own historical default. The discovery timeframe and the eventual execution timeframe need not match — and, as of Sec 2's own v1.9 reversal, the execution side is now fully open as well (no timeframe assumed in advance for either side).

## 0.5.11 Interactions must be economically motivated, not blindly multiplied

Only test an interaction that has a stated reason to exist before testing it (examples: macro surprise × existing positioning extreme; rate-differential change × EUR/USD's own price location; futures/spot divergence × liquidity state; volatility regime × breakout/reversal; order-flow imbalance × prior level; session liquidity × information arrival). This is Sec 83's own anti-multiple-testing discipline applied specifically to the newly broadened data scope.

## 0.5.12 Research ledger fields for a non-OHLC-dependent screen

Every screen recorded in `reports/RESEARCH_LEDGER.md` should state, in addition to the fields already required by this document's own Sec 85-equivalent discipline: the mechanism; the information source and its exact variable definition; the causal-availability determination (Sec 0.5.6); the data source and its own coverage/publish-lag; development and validation periods; sample size; effect size and direction; statistical significance; robustness; costs where applicable; limitations; and final status with the reason for continuation or closure. Any finding depending on a data source outside the core Dukascopy OHLC+spread corpus must be explicitly labeled with that source (e.g. `OHLC+COT`, `OHLC+rates`, `OHLC+DXY`) — mirroring the sibling MNQ program's own `OHLC+MBO`/`OHLC+options` labeling discipline — so a discovered edge's own true data dependency always stays transparent, never implied to be simpler or more universally accessible than it actually is.

## 0.5.13 Think deeper before testing — the standing research loop

A long NULL streak is not license to lower the standard; it is information about where the signal is NOT, and a reason to move to a different information source or mechanism, not merely a different parameter. The standing loop for every new research direction is: **Observe → hypothesize mechanism → identify information needed → acquire/extract data → define causal test → preregister → test → validate → challenge → classify → learn → generate the next mechanism.** This explicitly replaces "generate another chart pattern → backtest → repeat" as the default mode of work.

## 0.5.14 Current priority

New information sources and deeper mechanisms are now prioritized over further pure-OHLC pattern generation. FX_H5/FX_H17 (volatility persistence), FX_H23 (session-transition price-location, statistically real but cost-rejected), and FX_H26 (extreme-move reversal, statistically real but decisively cost-rejected even for the cheapest-to-trade subset) remain useful clues, not anchors. If a genuinely strong mechanism requires a dataset this environment cannot obtain, say so explicitly and record it as an open item rather than forcing a weaker proxy or an OHLC-only workaround. The objective is not to produce a strategy every week — it is to find out whether a real, causal, economically meaningful directional edge exists in major FX, and to find it wherever the information actually is.

**Superseded in emphasis by v1.4, §0.6 below (2026-09-13), not retracted**: everything in §0.5 remains true and binding as the general dynamic/mechanism-first/data-source-agnostic philosophy governing this entire program. What changes is which specific research direction gets the program's own active attention next — §0.6's own Macro Information / Pre-Release Pricing Program is now that direction, and further one-off `OHLC+X` technical/macro-proxy screens in the FX_H-numbered style (the FX_H27–FX_H38 pattern of testing a single data source against a single mechanism and moving on) are explicitly de-prioritized until §0.6's own Phase 1 is properly established (§0.6.20's own phase-gate criteria) — not because that style of screen is wrong, but because §0.6 represents a deeper, more structurally promising line of inquiry that deserves sustained, undivided attention rather than being interleaved with further scattered one-off tests.

**Superseded again by v1.17, §0.7 below (2026-09-20), not retracted**: §0.6's own emphasis is itself now paused, not closed (§0.7.0) — following an honest, owner-requested status review of §0.6's own most rigorous test (the labor-level holdout), the FX_H-numbered track this paragraph once de-prioritized is now the active priority again, reactivated under §0.7's own four-source-of-edge framework and Phase A/B/C sequence rather than the older, more scattered one-off `OHLC+X` style. §0.7 governs current priority; this paragraph remains accurate historical record of the 2026-09-13 decision it describes.

---

# 0.6 THE FX MACRO INFORMATION / PRE-RELEASE PRICING RESEARCH PROGRAM (v1.4, 2026-09-13)

## 0.6.0 Owner-directed redirect and scope of the change

**Given directly by the owner as a "MAJOR RESEARCH-DIRECTION CHANGE," in full, dated 2026-09-13, following FX_H1–FX_H38's own cumulative record (real volatility/range-persistence structure, almost no robust directional information, and a long run of ad hoc `OHLC+X` single-source screens under §0.5).** This is not a request to search for another technical trading strategy, and not a request to predict the exact value of any economic release. It is a request to build, first, a disciplined framework for detecting — before an official economic release — whether the accumulating evidence favors a stronger-than-expected or weaker-than-expected outcome, with useful probabilistic reliability, and only afterward to test whether the FX market prices that evidence with an exploitable delay.

**What this does NOT do**: no existing frozen or classified hypothesis (FX_H1–FX_H38, all statuses) is reopened, altered, or invalidated by this redirect — every one of them stands exactly as recorded in `reports/RESEARCH_LEDGER.md`, per §109's own reopening policy (starting a new research direction is never itself a reopening of a different direction's own closed work). The sibling MNQ/XAU-USD program is entirely unaffected. **What DOES change**: until §0.6's own Phase 1 is properly established (§0.6.20), do not spend further research effort on additional one-off `OHLC+X` technical/macro-proxy screens in the FX_H-numbered style merely to keep producing screens — the active priority is building the information framework below. A hypothesis genuinely worth testing immediately because it falls naturally out of this new framework's own early findings is not blocked by this — the restriction is on drifting back into unrelated ad hoc pattern-testing as a default activity, not on all research activity generally.

**Superseded by v1.17, §0.7 below (2026-09-20), not retracted**: this de-prioritization of the FX_H-numbered track is itself now reversed — §0.7.0 pauses §0.6 (this section) in turn, and the FX_H track is the active priority again, reactivated under a sharpened operational framework rather than resumed exactly as it was left. Everything else in this section (the scope of what §0.6 does not reopen or invalidate) remains accurate and unaffected.

## 0.6.1 The central research question

**Can information that becomes available before an important economic release allow us to determine, with useful probabilistic reliability, whether the upcoming release is likely to be stronger or weaker than expected — and can we detect when the FX market has not yet fully priced that information?** This is explicitly NOT a request to predict the exact released value (e.g. "NFP will be 187,000"). It is a request to reach evidence-based statements of the shape "the evidence increasingly suggests this release is likely to be stronger than expected" or "...weaker than expected," and then to study, separately: (1) how early such evidence becomes detectable; (2) how it accumulates day by day; (3) whether the FX market begins repricing before the official release; (4) which currencies become systematically stronger or weaker as evidence accumulates; (5) whether there are recurring situations where the fundamental evidence is strong but the market has not yet repriced; (6) whether those situations eventually produce a tradable entry; (7) what the best execution mechanism is — but only after stages 1–6 are validated. Every claim produced under this program follows §106's own five-kind communication standard, with a sixth discipline layered on top specific to this program: use probabilistic language only ("evidence currently favors X," never "X will happen") — restated in full at §0.6.17.

**Read this alongside, not instead of, §0.6.43's own later, broader restatement of the main research question — the two are not in tension, but this one, read alone, can understate the point.** As stated here, this question is framed around anticipating a specific upcoming release. The fuller picture (§0.6.43, added 2026-09-19): relative currency strength and weakness is a continuously evolving STATE built from accumulated evidence, not tied to any single release — it can exist and change on a day with no scheduled release at all (§0.6.41), and the framework's own real test is whether that accumulated state correctly identifies which currencies/directions are worth a technical system's attention, never whether any one announcement's own surprise predicts price on its own (a genuinely different, narrower, component-level question — §0.6.43 draws this boundary explicitly, prompted directly by this program's own recent FX_H44 screen).

## 0.6.2 The evolving macro-evidence-state model

Treat every currency as having a continuously evolving information state, not a one-time forecast. For each currency, continuously ask: is the economic picture improving or deteriorating; is inflation becoming more or less persistent; is employment strengthening or weakening; is growth improving or deteriorating; is monetary policy becoming more hawkish or dovish; are market expectations changing; is the currency becoming relatively stronger or weaker than other currencies; is global risk sentiment helping or hurting this currency. A currency's own macro state might read, illustratively: employment positive, inflation supportive of hawkish policy expectations, growth positive, Fed expectations hawkish, risk sentiment mixed, market pricing only partially adjusted. Comparing two such states (e.g. USD strong, EUR weak) identifies EUR/USD as a **candidate for attention** — never automatically a trade. Every such candidate must still be tested per §0.6.20's own Phase 2/3 gates before any trading conclusion is drawn.

## 0.6.3 Explicitly reject exact-value forecasting as the target

The target variable is directional/economic-implication surprise (stronger-than-expected / weaker-than-expected / approximately in line / insufficient evidence), never the exact released number. For each release, determine what the economically meaningful directional interpretation actually is before building any test around it — do not impose a single generic template ("surprise = actual minus consensus, full stop") without checking whether that is actually the economically relevant framing for that specific release.

## 0.6.4 The four-layer "good/bad" discipline — never collapse these into one score

Never casually label a release "good" or "bad." Every release must be evaluated across four genuinely distinct, sometimes-contradictory layers, and a candidate hypothesis must state explicitly which layer(s) it actually operates on:

1. **Economic direction** — what does the release literally say about the state of the economy?
2. **Surprise direction** — was the release stronger or weaker than consensus/market-implied expectation?
3. **Monetary-policy implication** — does it make tightening/higher rates more or less likely, given the relevant central bank's own current reaction function?
4. **Currency implication** — does that policy-implication shift increase or decrease expected demand for the currency?

These four layers can point in different directions simultaneously (e.g. higher CPI is economically concerning but can be currency-bullish if it raises expected tightening; lower CPI is economically comfortable but can be currency-bearish if it accelerates expected cuts). A hypothesis that silently assumes economic-direction and currency-implication always move together is under-specified and must be corrected before testing.

## 0.6.5 Currency-information mapping — the Phase 1 information-ecosystem deliverable

For every currency in scope (at minimum USD, EUR, GBP, JPY, CHF, CAD, AUD, NZD — do not exclude a ninth currency if research later shows it matters), build and maintain a structured map of: major economic drivers (employment, inflation, growth, consumption, manufacturing, services, housing, wages, financial conditions, fiscal conditions); the relevant central bank's own policy framework and reaction function; commodity exposure where genuinely relevant (see §0.6.15); risk-sentiment exposure (see §0.6.14); and geopolitical exposure. Categories should be discovered and refined through actual research, not treated as a permanently fixed checklist. This map is a living reference artifact (a dedicated file under `reports/` or `data/`, not something to freeze verbatim into this document) — RESEARCH_RULES.md governs the *method* for building and maintaining it, not its own current contents, which will change as research progresses (mirroring the existing discipline that this document records methodology while `reports/RESEARCH_LEDGER.md` records findings).

## 0.6.6 Release mapping — for every major scheduled release

For every major release (NFP, CPI, GDP, retail sales, PMI/ISM, central-bank decisions, and others discovered to matter), document: what it actually measures; why it matters to the relevant currency; the expected market-transmission mechanism (per §0.6.4's own four layers); useful leading/coincident/lagging indicators for it (e.g., for NFP: ADP, initial and continuing jobless claims, JOLTS, ISM employment subcomponents, Challenger layoffs, consumer/business survey employment components, wage indicators, regional labor data, revisions, relevant company-level hiring/firing signals); typical publication timing and timezone; likely currency impact; and known sources of ambiguity (e.g. a strong NFP headline alongside a rising unemployment rate, weakening wages, or a downward prior-month revision — see §0.6.13's own "quality of a release" discipline). Do not assume any candidate leading indicator is actually useful — every one must be tested for genuine predictive content (§0.6.20) before being relied on, exactly as this program has already learned to do with COT/DXY/VIX-style external series (§0.5.6's own causal-availability test extends directly to every leading indicator considered here). **This cataloging is only the WHAT — §0.6.39 states the deeper WHY (understanding the underlying inputs a release is itself built from, and the belief-formation process of the people who watch them) that makes this more than a fixed checklist.**

## 0.6.7 Source hierarchy

**Tier 1 — primary sources**: central banks, national statistical agencies, government departments (labor, treasury), official economic agencies, official releases, official speeches, official minutes, official statements. This is the foundation and the ultimate ground truth for every fact used in this program.

**Tier 2 — high-quality financial journalism**: reputable outlets (e.g. Reuters and comparable) used to identify developments quickly, interpret data, discover what markets/economists are currently focused on, and surface information not conveniently aggregated at Tier 1. Never treated as primary evidence on its own — always traceable back to, or corroborated against, an actual Tier-1 fact where the claim itself is a factual one.

**Tier 3 — economic calendars**: used strictly for release schedules, consensus figures, previous readings, and stated importance/timing — never treated as the source of truth for the underlying economic content itself.

**Tier 4 — X/Twitter (and comparable real-time social sources)**: used as an information-*discovery* system only (surfacing that something has happened, and quickly), never as evidence on its own. Every item sourced this way must be tracked for: who published it; when; whether the underlying source is primary; whether it is independently corroborated; whether it contains genuinely new information or is merely repeating/reacting to something already known; whether it is measurable evidence or opinion/commentary. A single tweet is never, by itself, evidence — it is at most a pointer toward a primary source that must then be independently verified.

This source hierarchy is a specific instance of §106's own general source-hierarchy discipline (established fact > statistical evidence > engineering judgment > reasonable hypothesis > speculation) and of §0.5.5's own "search for data before declaring a hypothesis impossible, but do not manufacture data" rule — every source used under this program must still separately pass the causal-availability test at §0.6.8 before being used in any historical test.

## 0.6.8 Timestamp, publication-lag, and as-released (vintage) data discipline — absolute, non-negotiable

This restates and sharpens §0.5.6's own causal-availability test specifically for this program, where the stakes are higher because so much of the input data (survey releases, revised statistics, commentary) has a genuine, sometimes-ambiguous publish time. For every piece of information used anywhere in this program's own record, capture: publication date; publication time; timezone; source; source type (Tier 1–4); the original information itself; its interpretation; which currency and which economic variable it bears on; and an explicit determination of whether it was genuinely knowable before the specific historical decision point being reconstructed. **Never use information that was not genuinely available at that instant** — no future revisions, no later commentary explaining a past move with hindsight, no future consensus figures retroactively applied to a past date, no post-hoc "here is what really happened" articles substituted for what was actually knowable in real time.

**Vintage/as-released data is a specific, high-priority instance of this rule**: many economic series (NFP, CPI components, GDP, retail sales) are revised after initial release. Any historical reconstruction must use the value **as it was originally released at that historical moment**, never a later-revised value, even though the revised value is what a database query today will return by default. Where a genuine as-released/vintage data source is not available for a given series, this must be disclosed explicitly as a limitation (per §0.5.5's own no-fabrication rule) — approximating with the latest-available revised value is acceptable only as an explicitly labeled, disclosed compromise, never presented as equivalent to a genuine vintage series.

## 0.6.9 The evidence ledger

Maintain a chronological, per-currency evidence ledger with, at minimum: date; currency; the information item itself; source; the specific economic variable it bears on; its directional lean; its monetary-policy implication; a confidence label (§0.6.10); whether it constitutes genuinely new information (§0.6.11); and its own timestamp (§0.6.8). This ledger is the raw material the evolving macro state (§0.6.2) and the daily workflow (§0.6.17) are built from — build the evidence record first, and only then decide whether accumulated evidence is pointing consistently enough in one direction to matter, rather than converting each individual item into a trading signal in isolation.

## 0.6.10 Evidence accumulation, not one-shot forecasting

The central working hypothesis of this program is that evidence accumulates over the days preceding a release, and that tracking this accumulation may reveal a evidence-implied lean well before the release itself. Illustrative confidence progression (not a rule to force prematurely): low confidence → early lean → moderate evidence → strong evidence → high-conviction pre-release state. Do not force a currency's own state into one of these discrete labels before research has actually established that these particular labels, or this particular number of levels, are the right granularity — treat this as a hypothesis about how to represent accumulating evidence, itself subject to testing (§0.6.16's own "does a numeric score add value" discipline).

## 0.6.11 New information vs. repackaged information vs. opinion

Before treating any information item as evidence, classify it explicitly as: **high-value evidence** (historically useful and reliable, once tested); **medium-value evidence** (plausibly useful, not yet confirmed); **low-value evidence** (weak/noisy even after testing); **redundant** (substantively the same fact as something already in the ledger, e.g. five outlets repeating one underlying report is one piece of evidence, not five); **unverified** (needs independent confirmation before being weighted); or **opinion/commentary** (a person's own interpretation, not itself a fact — usable as context, never counted as independent evidence). This classification prevents the evidence ledger from silently becoming an unweighted pile of headlines, and is itself a testable design choice (§0.6.16), not a permanent fixed rule.

## 0.6.12 Consensus is the real baseline, not the release's own raw value

For every scheduled release, record the previous reading, the consensus expectation, the range of individual forecasts where available, any revisions to that consensus over time, and, where genuinely available, a market-implied expectation (distinct from a survey-based consensus). The specific research question this program actually cares about is: **does the accumulated evidence suggest a higher probability of a beat or a miss RELATIVE TO CONSENSUS** — not relative to the previous reading, and not in isolation. §0.6.20's own Phase 1 validation explicitly requires comparing this program's own evidence-based assessment against a consensus-only baseline, not merely checking whether the assessment correlates with the eventual outcome.

## 0.6.13 Release-outcome classification and "quality of a release"

Classify every historical release outcome as: **positive surprise** (materially stronger than expectation); **negative surprise** (materially weaker); **neutral/in-line**; or **ambiguous** (e.g. a strong headline number alongside contradictory components, an unfavorable revision to the prior month, or a deterioration in a component the market is known to weight heavily) — the ambiguous category is not a rounding error to be smoothed over, it is often the economically interesting case and must be investigated on its own terms, including which specific components or revisions the market actually reacted to. Beyond the headline/consensus comparison, evaluate a release's own **quality**: headline surprise, component-level detail, revisions, breadth (how many sub-series moved the same way), persistence (does it confirm or contradict the immediately preceding evidence trend), and policy relevance (does it plausibly move the reaction function) — a strong headline riding on weak, narrow, or already-priced components is a materially different signal from genuine broad-based strength, and a hypothesis must not treat them identically.

## 0.6.14 Risk sentiment as a tested regime variable, never a hardcoded rule

Investigate whether identifiable global risk regimes (risk-on: equities up, volatility down, credit improving, commodity currencies strengthening, safe havens weakening; risk-off: the mirror) exist and whether conditioning on them improves this program's own currency-strength classification. **Do not hardcode simplistic rules** ("stocks up → USD down," "stocks down → JPY up") — geopolitical shocks, inflation shocks, energy shocks, and US-specific growth shocks can each produce genuinely different cross-asset combinations, and a rule calibrated to one regime can be actively wrong in another (this is the same caution already learned concretely on this program at FX_H30, where prior-day VIX level failed to show a stable cross-pair ordering for an entirely different, already-established base candidate). If a risk-sentiment variable does not demonstrably improve the framework once tested, reject it rather than keeping it for its own intuitive appeal.

## 0.6.15 Commodity-currency relationships — tested per regime

Investigate CAD/oil, AUD/commodities-and-China-and-global-growth, NZD/global-growth-and-agriculture, JPY/energy-imports-and-global-risk, and CHF/safe-haven-demand as candidate relationships, but do not assume any of them is stable across time or regime — test each one explicitly, the same way §0.5's own currency-factor-dislocation family (§35–§37 of the pre-v1.3 document) already requires for cross-pair relationships generally.

## 0.6.16 Central-bank and policy-expectation framework

The key research question for every currency is not "does the economic data look good," but **"is new information changing the expected future path of monetary policy?"** — track, per currency: the current policy rate; the expected future policy path; rate-cut/hike expectations and how they are shifting; central-bank speeches, minutes, and policy statements; inflation and employment and growth trends as they bear specifically on that reaction function; financial-conditions indicators; and market-implied policy expectations wherever a reliable source exists (e.g. overnight-index-swap-implied paths, where obtainable — subject to the same causal-availability test as any other source, §0.6.8). A change in the expected policy PATH is frequently more FX-relevant than whether a single data print looks good or bad in isolation.

## 0.6.17 The daily workflow — "Daily FX Macro Map"

Every active research day on this program should produce a structured report, maintaining continuity with the prior day's own state (§0.6.19) rather than treating each day as an independent analysis, covering: (1) the current market regime and what is happening globally; (2) where market attention is currently concentrated (e.g. US inflation, an upcoming FOMC/ECB/BOJ decision, a growth shock, an energy shock, a geopolitical development, a major bond-market move) and which currencies are most exposed to that specific theme; (3) the risk-sentiment regime (risk-on/risk-off/mixed/uncertain — never forced if the evidence is genuinely mixed) with its own supporting evidence; (4) **the daily currency-strength/weakness map, per §0.6.35** (a currency ranking from strongest to weakest, based on evidence, not vibes, showing what changed since the prior day); (5) the biggest current macro divergences between currency pairs; (6) a structured per-currency section (evidence, upcoming catalysts, policy expectations, risk exposure) for each of USD/EUR/GBP/JPY/CHF/CAD/AUD/NZD; (7) **the upcoming-release calendar and any pre-release anticipations, per §0.6.32/§0.6.33** (expected/previous/leading-indicator-evidence/directional-lean/confidence/contradictions/invalidation-conditions, for every release close enough to warrant one); (8) **the daily pair-watchlist, per §0.6.36** (candidate pairs worth further research attention, explicitly not automatic trades); (9) what changed since the prior day's own report, and why (folded into (4) above per §0.6.35, restated here for completeness of the report's own structure); (10) what the research is currently waiting on (an upcoming release or data point that could materially change the current picture). **Every claim in this report uses probabilistic language** ("evidence currently favors stronger-than-expected employment," never "NFP will be strong"; "current evidence favors USD strength," never "USD will rise"; "EUR/USD is a candidate because EUR and USD evidence are diverging," never "sell EUR/USD") — this is a hard requirement of this program's own communication standard, layered on top of §106's existing five-kind classification.

## 0.6.18 Currency-relative comparison, without premature trade conversion

Build a systematic way to compare currencies pairwise (USD vs. EUR, USD vs. GBP, USD vs. JPY, and so on) without prematurely collapsing the comparison into a trade recommendation. A daily strongest/weakest ranking is an **observation tool**, not automatically a signal — a currency can be "strong" for structurally different reasons (its own economy improving; a hawkish central bank; another currency collapsing; favorable risk sentiment; safe-haven demand; rising yields; a positioning shift; commodity tailwinds), and the underlying mechanism must be understood before any trading inference is drawn (§0.6.25's own decomposition discipline exists specifically to force this distinction).

## 0.6.19 The macro-state history

Maintain a time series, per currency, of its own daily (or event-driven) macro state as assessed by this program — e.g. a chronological record showing USD moving from "neutral" to "mildly positive" to "positive" to "strongly positive" and back to "negative" over a period, alongside the evidence that drove each transition. This history is what eventually gets compared against realized FX price action in Phase 2 (§0.6.22) — without it, there is no way to reconstruct what this program's own framework would genuinely have believed at any past date, which is the entire point of the exercise.

## 0.6.20 The three-phase structure and phase-gate discipline

This program proceeds in three phases, and later phases are not begun until the earlier phase has genuinely earned its way there — this is a direct, high-stakes application of §58's own Discovery-vs-Validation separation and §59's own multiple-testing discipline, since this program's own combinatorial space (many currencies × many indicators × many releases × many time windows × many thresholds × many sources × many possible scoring systems) is unusually large and unusually prone to overfitting if phases are skipped or blurred.

**Phase 1 — build the information framework.** Deliverables: the currency information maps (§0.6.5); the release maps (§0.6.6); the source hierarchy in concrete, sourced form (§0.6.7); the evidence ledger design and its first populated entries (§0.6.9); the evidence-classification scheme (§0.6.11) and whether it needs refinement; the consensus-comparison framework (§0.6.12); the daily-workflow template in actual use (§0.6.17); and the macro-state history mechanism (§0.6.19), running long enough to have accumulated a genuine historical record, not just a design document. **Phase 1 success criteria** (all required before proceeding): the information sources can be gathered reliably; information can be timestamped and vintage-controlled per §0.6.8; the evidence can be organized into the ledger; the framework can distinguish strong/weak/uncertain conditions in practice, not merely in principle; the framework updates dynamically day to day; the framework classifies upcoming releases (stronger/weaker/in-line/insufficient-evidence) **better than a naive consensus-only baseline** (§0.6.12's own explicit comparison, computed and reported, not assumed); the framework does not depend on hindsight (spot-checked, not merely asserted); and the framework has been checked against genuinely out-of-sample historical periods, not only the period it was designed against.

**Phase 2 — validate the information framework, and only then study market pricing, against history.** Two genuinely distinct sub-questions, in this order: **(2a)** for each historical release, reconstruct what was actually knowable at T-30 days, T-14, T-7, T-3, T-1 day, and T-1 hour (the exact windows are themselves a research question, not fixed in advance), compare this program's own pre-release evidence-based assessment against the actual outcome (relative to consensus, not the raw print), and compute directional accuracy, precision/recall where meaningful, false-positive/false-negative rates, and calibration, broken out by currency, by release type, by regime, and over time — explicitly testing whether this evidence-based process beats the consensus-only baseline (§0.6.12), and rejecting or redesigning the framework if it does not. **(2b)**, only once (2a) shows genuine incremental value: reconstruct historical FX price behavior around each event across a range of pre-event and post-event windows (illustratively 30/14/7/3/1 days before; 12h/6h/3h/1h/30m/15m before; immediately after; 5m/15m/30m/1h/4h after — the exact windows are themselves to be researched, not fixed), and classify what actually happened into one of five outcome types: (A) the evidence strengthens and price does nothing — a candidate future opportunity; (B) the evidence strengthens and price immediately, fully adjusts — probably not exploitable; (C) the evidence strengthens and price adjusts gradually as evidence accumulates — the most interesting case; (D) price moves before the evidence used by this program's own framework does — investigate whether a different, faster information channel explains it, never assume this program's own explanation is complete; (E) price moves in the opposite direction from the evidence — investigate why, without forcing the expected explanation onto an inconvenient result. **Phase 2 success criteria**: the macro information genuinely predicts FX direction beyond the consensus baseline; the point at which the market begins pricing it is identifiable; the currencies/pairs that respond most clearly are identified; the market regimes that matter (if any) are identified; the effect survives realistic transaction costs (§0.6.27); and the effect is stable across genuinely independent historical periods, not merely within the period it was discovered in (mirroring §66–§68's own walk-forward/replication discipline).

**Phase 3 — entry, execution, and strategy engineering, only after Phase 2 is cleared.** Only once specific pre-release information states have demonstrated genuine, out-of-sample predictive value does entry-mechanism research begin (§0.6.25) — this mirrors §II.9-equivalent Stage 1/2/3 capital-scaling discipline already established elsewhere in this program's own sibling projects: the mechanism must be validated before it is engineered into a tradeable signal, never the reverse.

**A hypothesis under this program may honestly fail at any phase — and that is a valid, complete, reportable result, not a setback to route around**: if the phenomenon does not exist, say so; if it exists only for one currency, say so and name which one; if it exists only for one release type, say so and name which one; if it exists only in a specific regime, identify the regime; if it exists but transaction costs eliminate it, reject it as a trading strategy while preserving the research finding itself (per §71's own standing "null results are valuable" discipline) — promote a candidate to serious strategy research only if it survives every one of these tests in turn.

## 0.6.21 Comparing the information model against a naive baseline — the specific test that decides Phase 1→2

Before any further work is trusted, explicitly compute and compare: consensus-only classification accuracy vs. (consensus + this program's own accumulated pre-release evidence) classification accuracy, on the same historical release set, using the same accuracy/calibration measures. If the evidence-augmented model does not measurably beat the consensus-only baseline, the framework (or the specific evidence sources feeding it) must be reconsidered or rejected — this is not optional, and a beautiful-looking evidence ledger with no measured incremental value over consensus alone does not constitute a Phase 1 pass.

## 0.6.22 Anti-hindsight discipline specific to historical reconstruction

When reconstructing any historical date, use strictly: the as-released (not later-revised) values of every economic series involved (§0.6.8); the consensus/expectation figures that were actually current as of that date, not a figure revised after the fact; no post-event commentary or analysis used to inform the pre-event assessment; and no information published after the specific decision point being reconstructed, however tempting it is to use a modern, more complete news search to "fill in" a past date's own information set. Every historical observation should be as-of a specific instant wherever this is achievable, and any place where it cannot be fully achieved (a vintage series unavailable, a historical consensus figure not independently verifiable) must be disclosed as an explicit limitation on that specific test's own reliability, per §0.5.5's own no-fabrication rule.

## 0.6.23 Pair selection and basket-vs-single-pair decomposition (Phase 3)

Given a strongest and a weakest currency by evidence, the cleanest expression is not automatically the obvious pair (e.g. strong-USD + weak-EUR does not automatically mean EUR/USD is the best vehicle) — pair selection must also weigh liquidity, spread, volatility, event exposure, correlation, execution cost, session, central-bank risk, and commodity exposure specific to that pair. Separately, investigate whether a given finding is better expressed as a single pair or as a basket (e.g. long USD against several currencies simultaneously) — this can help distinguish a genuine "USD strength" phenomenon from what might actually be "EUR weakness" specifically, a materially different claim requiring a materially different hedge/exposure.

## 0.6.24 Mechanism decomposition — what is actually being exploited

Before treating any currency move as confirmation of this program's own domestic-macro thesis, decompose it (where practically possible) into: domestic macro evidence; relative monetary-policy expectations; the global risk regime; a commodity-specific shock; a geopolitical shock; and positioning/technical effects (this last category explicitly overlapping with, and reusable from, this program's own already-existing COT-positioning work at FX_H27/FX_H28/the new FX_H38-style consensus-extreme interaction). Knowing *which* mechanism actually drove an observed move materially changes how much confidence to place in the framework's own domestic-macro-evidence signal specifically, versus a coincidental co-movement with an unrelated risk-sentiment shock.

## 0.6.25 Costs and release-time execution realism (Phase 3)

Once entry research begins, apply §52–§53's own existing cost-modeling discipline in full (spread, commission, slippage, execution effect), with one release-specific sharpening: **scheduled-release windows can produce spread widening, gapping, slippage, and genuine liquidity discontinuities that an ordinary intraday cost assumption will understate** — never assume a theoretical mid-price fill at an exact release-time timestamp is realistically executable; model event-time execution degradation explicitly and separately from ordinary intraday cost assumptions (§42's own existing release-time caution, sharpened here specifically for this program).

## 0.6.26 Capital sizing deferred

Exactly as §II.1-equivalent capital-neutral-discovery discipline already established on this program's own sibling projects: do not size, or reject a candidate based on, any particular account size until the underlying information edge has been shown to exist and survive realistic costs. Stop distance, position sizing, and capital requirements are Stage-2/Phase-3 *outputs* of a validated mechanism, never Phase-1/Phase-2 *inputs* that constrain which mechanisms get investigated.

## 0.6.27 Multiple-testing and anti-overfitting control specific to this program's own scale

This program's own combinatorial space (many currencies × many indicators × many releases × many time windows × many thresholds × many sources × many possible scoring systems) is unusually large. Apply §59's own existing discipline with extra rigor here specifically: track the cumulative number of hypotheses formulated and tested under this program; track how many reach significance and at what rate (relative to what pure chance would produce, mirroring this program's own already-established placebo-diagnostic precedent at the sibling MNQ program); maintain the discovery/validation split religiously; test parameter robustness before trusting any single threshold; and apply PSR/DSR/PBO/CPCV (§69) wherever the program reaches a stage where they are actually meaningful (a two-gate statistical test on real return data, not on a qualitative evidence-classification accuracy score, where a different, appropriately-adapted set of statistical tools — precision/recall/calibration, §0.6.21 — is the right toolkit instead).

## 0.6.28 What this program explicitly does NOT do

Do not: immediately search random technical indicators as a substitute for this framework; immediately optimize entries before Phase 1/2 are cleared; treat predicting the exact released number as the goal; assume "good data" mechanically implies "currency up" without going through the four-layer discipline (§0.6.4); assume a risk-sentiment regime behaves identically across different kinds of shocks (§0.6.14); treat every social-media post or every news article as independent evidence (§0.6.7/§0.6.11); use future revisions, hindsight explanations, future consensus figures, or post-event analysis in any pre-event reconstruction (§0.6.8/§0.6.22); overfit thresholds or rescue a failed hypothesis by adjusting it after seeing its own result (§0.5.13's own anti-rescue discipline, unweakened); manufacture a signal where the evidence does not support one; convert every daily currency ranking into an automatic trade (§0.6.18); or assume that a currently-strong currency must keep strengthening, or that a fundamental improvement must translate immediately into price.

## 0.6.29 The standing continuous research loop

`NEW INFORMATION → SOURCE VERIFICATION → TIMESTAMP → ECONOMIC INTERPRETATION → CURRENCY IMPACT → POLICY IMPLICATION → RISK-SENTIMENT IMPLICATION → UPDATE CURRENCY STATE → UPDATE UPCOMING-RELEASE ASSESSMENT → COMPARE AGAINST MARKET EXPECTATIONS → WATCH MARKET PRICING → RECORD WHAT HAPPENED → LEARN → IMPROVE THE FRAMEWORK.** Framework improvements discovered through this loop must be documented and tested (per §58's own Discovery/Validation separation), never silently changed mid-stream in a way that would make a prior day's own recorded assessment unreproducible.

**Owner-directed sharpening (2026-09-16): this program must not simply follow a fixed checklist and wait for scheduled releases — it must continuously respond to what is actually happening.** Every new primary-source release, central-bank communication, economic update, positioning change, commodity shock, or meaningful shift in expectations can potentially alter the state, and the standing loop above is not fully applied on any given pass until it has explicitly asked, for whatever new item triggered it: **What changed? Which currency does it affect? Which macro dimension does it affect (§0.6.2's own six)? Does it strengthen or weaken the existing evidence? Does it create a contradiction (§0.6.7's own cross-check discipline)? Does it change an upcoming-release anticipation (§0.6.32/§0.6.33)? Does it create or remove a meaningful currency divergence (§0.6.18)? Does that divergence change today's own pair-watchlist (§0.6.36)?** This is not a separate procedure from the loop already stated above — it is that same loop, made explicit enough to actually check against on every pass, so the system stays a living research process rather than a collection of static reports connected only by a shared file naming convention.

## 0.6.30 The initial blueprint deliverable — definition of done for starting Phase 1

The first concrete work product under this program (distinct from this RESEARCH_RULES.md section itself, which defines the *method*) is a research blueprint covering: the currency information maps (§0.6.5) for all eight initial currencies; the release maps (§0.6.6) for the major scheduled releases already known to matter (NFP, CPI, GDP, retail sales, PMI/ISM, and the relevant central-bank decisions for each currency); the source hierarchy in concrete, actually-identified form (§0.6.7 — specific named sources, not just the four tiers in the abstract); the daily-workflow template (§0.6.17) ready for actual use; the risk-sentiment framework design (§0.6.14); the timestamp/as-of framework and vintage-data handling plan (§0.6.8); the evidence-ledger schema (§0.6.9); the macro-state-history schema (§0.6.19); the pre-release classification framework (§0.6.3/§0.6.13); the exact operational definition of "stronger/weaker than expected" for each release type (§0.6.3); the Phase 1→2 and Phase 2→3 gate criteria restated in this program's own concrete terms (§0.6.20, already defined above — restate with any refinements found while building the rest of the blueprint); and the NULL/MARGINAL/PROMISING/SUPPORTED-equivalent classification this program will use for its own evidence-vs-outcome findings (reuse §105's existing seven-way taxonomy unless a genuine reason to extend it is found, mirroring how §0.5.9 added REJECTED FOR ECONOMICS only after a genuine need was identified, never speculatively). This blueprint is expected to live as a dedicated set of files (currency maps, release maps, a source registry, ledger/schema definitions) under `reports/` and/or `data/`, not pasted verbatim into this document — this document records that the blueprint is required and what it must contain, per this project's own standing practice that RESEARCH_RULES.md governs method while dedicated files carry the actual evolving content (§0.6.5's own explicit statement of this same principle).

**Status (2026-09-13): built.** `reports/macro_program/` now holds all 8 blueprint files (`README.md`, `CURRENCY_MAPS.md`, `RELEASE_MAPS.md`, `SOURCE_REGISTRY.md`, `EVIDENCE_FRAMEWORK.md`, `DAILY_WORKFLOW_TEMPLATE.md`, `RISK_SENTIMENT_AND_COMMODITY_FRAMEWORK.md`, `PHASE_GATE_CRITERIA.md`) plus schema-only starter files for the evidence ledger and macro-state history (`evidence_ledger.csv`, `macro_state_history.csv`, both currently zero data rows). This is the design/scaffolding deliverable only — no Phase 1 success criterion has been tested yet (`PHASE_GATE_CRITERIA.md` restates §0.6.20 concretely); several genuine data-acquisition gaps are disclosed within the blueprint itself (no non-USD sovereign-yield series, no commodity price series, none of the standard NFP/CPI leading indicators — ADP, jobless claims, JOLTS, ISM components — held locally yet) and block full evidence-ledger population until resolved.

## 0.6.31 Publication-lag data sources — accumulate the lagged series daily to anticipate, never treat a delayed reading as "now"

**Owner-directed sharpening (2026-09-15), given directly after the daily workflow logged a CFTC COT positioning reading as if it described current market state: "we get COT data but it's delayed, right? ... we are accumulating evidences as they come to get updated every day so that at the end we know how good the announcement will be or bad... when we get delayed things, opportunities have already gone. So for COT and any other thing we should also be accumulating every day."** This section formalizes that instruction into a standing, general discipline — not a COT-specific patch — covering every data source this program uses whose own publication date structurally lags the date/period it actually describes.

**Name the problem precisely: two separate clocks, not one.** Every data point has (a) an **as-of date** — the moment or period the data actually describes — and (b) a **publication date** — the moment it first becomes knowable at all. For most releases already handled under this program (a CPI print, a central-bank decision, a same-day speech) these two clocks read the same day, so the distinction has not needed its own name. For a structural class of sources, the gap between them is large and *by design*, not accidental: the CFTC's own weekly Commitments of Traders (COT) report describes speculative positioning as of the prior **Tuesday's close**, but the CFTC itself does not publish it until the following **Friday afternoon** — roughly a 3-day gap baked into the report's own construction, before any further delay a search engine takes to index it. The same structural pattern recurs across many other sources already in active use on this program: the Fed's own Beige Book (anecdotal conditions gathered over the ~6 preceding weeks, published roughly two weeks ahead of the FOMC meeting it feeds); weekly initial jobless claims (describes a week that closed several days before release); ADP/JOLTS; a national statistical agency's own explicitly-labeled "advance" or "preliminary" estimate (e.g. Statistics Canada's own retail-sales advance estimate, already logged this cycle, built from a partial-response sample precisely because it trades completeness for speed); and monthly business/consumer-sentiment surveys (ANZ's Business Outlook, the KOF Barometer, NFIB, GfK) whose own survey window closes days-to-weeks before the release date.

**This is a genuinely different concept from §0.6.8's own vintage/revision discipline, and both apply simultaneously wherever relevant.** §0.6.8 governs a value being *revised* after its own original release (the first-published NFP figure differs from what a database returns today). Publication lag is about the gap between a release's own as-of date and the date it first becomes knowable *at all* — this gap exists even for a figure that is never revised. A first-release, permanently-unrevised COT report is still structurally stale the instant it is published, because the positions it reports are already several days old by construction. **Every evidence-ledger entry for a publication-lag source must therefore record both dates explicitly and distinctly** — the as-of date/period the data describes goes in `pub_date`/`pub_time` exactly as already required; the source's own known or estimated publication lag, stated as a concrete duration, goes in `vintage_note` (e.g. "CFTC COT: reports the Tuesday close, published the following Friday — already ~1 week old the moment it is checkable" — not a vague "may be stale" hedge).

**Never phrase a lagged reading as describing the market's or the economy's own CURRENT state — this is the specific error the owner's own instruction was given to correct.** "USD net-long positioning is at a 10-year high" is a claim about a specific prior Tuesday, not about today, and must be written that way in the `raw_information` field itself every time ("as of the week ending [date], USD net-long positioning was at a 10-year high"), not merely flagged in a disclaimer elsewhere.

**This does NOT make a lagged reading useless, and this section must not be read as discouraging its use — quite the opposite (owner clarification, same day, following a first round of this section's own drafting): the entire point of this program is to anticipate an upcoming release or decision using whatever primary evidence accumulates ahead of it, same-day or lagged, so that by the announcement date this program already has a reasoned view of which way things are heading, and — where the research has earned the right to act on it (Phase 3, §0.6.20) — can act on that anticipation rather than waiting for confirmation and finding the opportunity already gone.** A single lagged reading's own literal number is stale the moment it is checked; the ACCUMULATED TREND built from successive readings of the same recurring series is exactly the kind of forward-looking, anticipatory input every other source in this ledger is gathered to provide (§0.6.1/§0.6.10) — two consecutive weeks of speculators unwinding a crowded short is real, current information about where market psychology is heading into a decision, even though neither individual weekly count is itself "as of today." The discipline this section enforces is narrower and more specific than "do not use lagged data": **never claim a lagged reading tells you the literal position size or economic condition right now — but build and use the trend it forms, exactly as intended, to inform today's own forward-looking anticipation of what is coming next.**

**Apply the exact same daily-accumulation discipline this program already applies to fresh news (§0.6.10) to every recurring, lag-structured series — not a one-time check.** A single COT reading logged once and never revisited defeats the entire purpose of this program's own evidence-ledger design, which exists specifically to build an accumulating record ahead of a decision, not to snapshot one convenient moment. Because COT (weekly), jobless claims (weekly), the Beige Book (~8×/year), ADP (monthly), business/consumer-confidence surveys (monthly), and advance/preliminary official estimates (monthly, ahead of their own later revision) all publish on a known, recurring cadence, the standing daily workflow (§0.6.17) must check, every session, whether a fresh release of each such series relevant to that day's own currencies is now available — exactly as it already checks for fresh news and upcoming decisions, not as a separate or optional step. **Each new release is its own new evidence-ledger entry — never silently overwritten, and never treated as replacing or superseding the prior reading in place.** By the time the scheduled event or decision a lagged series bears on actually arrives, the ledger should hold the *full accumulated trajectory* of that series (e.g. successive weekly COT readings showing a positioning extreme building, then easing, then building again) rather than a single frozen snapshot from whenever it was first noticed. This is a direct, specific instance of this program's own already-established lesson (recorded in the daily-workflow's own working memory) of tracing a probability or sentiment trend across multiple dated points rather than resting on one number — publication-lag series are simply the case where that lesson is load-bearing by construction, not merely good practice.

**Disclose, never paper over, the resulting asymmetry in how "current" different parts of the evidence ledger actually are.** A same-day central-bank statement and a week-old COT reading sitting side by side in the ledger are not equally fresh, even though both are genuinely knowable as of today — the daily report (§0.6.17) and any Phase 2 comparison against realized outcomes (§0.6.22) must account for this explicitly, weighting a lagged series as trend/context evidence, never as though it carried the same immediacy as a same-day release. Where a discrepancy shows up between two readings of the same lagged series at different points in its own cadence (e.g. a "positioning turning bullish" characterization from one week's report against a "net short" breakdown from the very next week's), this is not automatically a contradiction requiring rejection (§0.6.7's own cross-check discipline) — check first whether it is simply the lagged series' own trend genuinely moving, and disclose either finding openly rather than silently picking one reading.

**Score the lag-informed anticipation against the real record once it exists — exactly what Phase 2 already requires generally (§0.6.20's own (2a), §0.6.21, §0.6.22), applied here specifically to publication-lag evidence, not a new, separate test.** Once the release or decision a lag-structured trend was accumulated to anticipate has actually happened, compare what the accumulated trend implied beforehand against the real, non-delayed outcome, and record honestly whether it helped — using the same probabilistic standard already established for this program as a whole (owner-directed, same day: **"we don't have to be always 100% correct"**): the goal is to anticipate more often than a naive consensus-only baseline (§0.6.21), not to be right every single time. A lag-informed trend that is directionally useful most of the time, even though every individual weekly reading feeding it was itself a little stale, is exactly the kind of edge this program exists to find — do not discard a publication-lag input merely because one particular reading was later shown to have already been overtaken by events at the moment it was used; judge it, like every other evidence source, on whether the accumulated record it built anticipated outcomes better than not having it, across many instances over time, never on a single after-the-fact miss.

**This section generalizes to any future data source sharing the same structural property**, regardless of which specific series it is: the test is simply whether a source's own publication date lags its own as-of date by a materially informative amount. Where yes, all three disciplines above — dual-date disclosure, mandatory recurring re-check and accumulation, and outcome-scored validation — apply without exception. `EVIDENCE_FRAMEWORK.md` and `DAILY_WORKFLOW_TEMPLATE.md` (§0.6.30) should be updated to reflect this discipline concretely the next time either is revised, rather than leaving it to live only in this section.

## 0.6.32 The upcoming-release calendar and pre-release anticipation layer

**Owner-directed addition (2026-09-16)**, given as a structured 12-point specification after reviewing this program's own first cycle of daily evidence-gathering: *"the program should now maintain a calendar of important upcoming economic and policy releases across all eight currencies... on every research pass, the system should check what important releases are approaching and determine whether there is enough current evidence to form a pre-release anticipation."* **A unifying instruction governs everything added in this section through §0.6.38: the existing 8-currency × 6-dimension macro state (§0.6.2/§0.6.5/§0.6.19) is the permanent foundation and is not replaced, superseded, or duplicated by anything below — `evidence_ledger.csv` and `macro_state_history.csv` keep working exactly as already specified; every new layer below is built strictly on top of that foundation, drawing from it and feeding back into it.**

This formalizes, as its own standing, explicit layer, something the daily workflow (§0.6.17) has so far done only implicitly and reactively (checking FOMC/BoE/BOJ/SNB status each pass because those four happen to be this week's headline events, without a maintained, comprehensive calendar across every release type and every currency).

**Maintain a living upcoming-release calendar** covering, at minimum, CPI, PPI, NFP/employment, unemployment, wages, GDP, retail sales, PMI/ISM, central-bank decisions, and any other release type discovered to materially move a currency's own state (§0.6.6's own release-mapping work is the reference for WHAT each release measures and WHY it matters; this calendar is the operational WHEN, kept current) — for all eight currencies, not just whichever is in the news that day. This calendar is a dedicated living file (`reports/macro_program/UPCOMING_RELEASE_CALENDAR.md`, per this project's own standing practice that RESEARCH_RULES.md governs method while dedicated files carry evolving content, §0.6.5), refreshed as releases resolve and new ones enter the visible window.

**On every research pass**, check which releases are approaching (a rolling window, illustratively the next 1-14 days, itself a research question not fixed in advance) and, for each, determine: is there currently enough accumulated evidence (per §0.6.9's own evidence ledger) to form a genuine pre-release anticipation, or is the evidence still insufficient? Do not force a lean where the evidence does not yet support one — "insufficient evidence" is a valid, expected, and often-correct answer, not a research failure (mirroring §0.6.13's own treatment of "ambiguous" as an economically interesting category in its own right, not a gap to be smoothed over).

**For each release with enough evidence to support a lean, record an explicit anticipation using exactly the same vocabulary already established at §0.6.3**: stronger than expected / weaker than expected / roughly in line / insufficient evidence. **Do not attempt to anticipate the exact released number** unless doing so becomes its own separately pre-registered, justified research question distinct from this layer's own purpose — the goal here is the same direction-of-surprise-relative-to-consensus target already fixed at §0.6.3/§0.6.12, extended from "the release closest in time" to "every material release on the calendar, continuously." This is not a new target variable — it is the existing one, applied comprehensively and proactively rather than reactively.

## 0.6.33 The timestamped pre-release record and the freeze discipline

**Owner-directed addition (2026-09-16)**: *"every anticipation must have a clear cutoff... before an announcement occurs, the system should preserve what the research believed at that point... previous versions must remain preserved... once the release happens, the final pre-release state should be frozen permanently... the program must never change yesterday's anticipation simply because today's announcement revealed what actually happened."*

This is a specific, load-bearing sharpening of §0.6.22's own anti-hindsight discipline, made concrete as an operational file-handling rule rather than a general principle stated once. **For every release tracked under §0.6.32, maintain a per-release anticipation record showing, at each point in time the anticipation was updated: the current lean (per §0.6.32's own four-way vocabulary); the supporting evidence (by entry ID, §0.6.9); the contradictory evidence, if any, disclosed openly rather than omitted (§0.6.13's own "ambiguous is not a rounding error" discipline applies directly); the consensus expectation as of that update (§0.6.12); and a timestamp for the update itself.** This is genuinely distinct from the macro-state-history's own REPLACE-not-append convention (§0.6.19, one row per currency per day, overwritten as the day's own picture firms up) — a pre-release anticipation record is a **timestamped sequence of versions, each one preserved, never replaced**, precisely because the whole point is to be able to reconstruct exactly what the research believed at any given moment before the release, not only its own final, most-refined view.

**The freeze rule is absolute and has no exception**: the moment a tracked release's own outcome becomes known (confirmed via primary source, per the standing false-positive discipline this program has already twice demonstrated in practice — the two independently-caught "Fed already hiked" false positives around the same FOMC decision — treat that discipline as doubly reinforced by direct experience, not merely theoretical), the anticipation record's own final pre-release version is frozen exactly as it stood at that instant and never edited again. Any subsequent realization ("we should have weighted X more heavily," "in hindsight the contradictory evidence was the more important signal") is recorded as a **separate, clearly-dated commentary entry in the event-validation ledger (§0.6.37)**, never as a retroactive edit to the frozen anticipation itself — this is the single mechanism that makes this program's own eventual Phase 2 comparison (§0.6.20's own (2a), §0.6.21) trustworthy rather than self-flattering. A framework that could quietly improve its own past calls after the fact would not be measuring anything real.

This record lives as a dedicated file (`reports/macro_program/PRE_RELEASE_ANTICIPATION_LOG.csv`, schema: `release_id, currency, release_type, as_of_timestamp, current_lean, supporting_entry_ids, contradicting_entry_ids, consensus_expectation, is_frozen, frozen_at_timestamp`) — append-only by construction, exactly like the evidence ledger itself (§0.6.9), for the same reason.

## 0.6.34 The weekly macro heatmap

**Owner-directed addition (2026-09-16)**: *"at the beginning of each week, create a weekly macro heatmap covering all eight currencies... it should be a living document, not a static weekly report... by the end of the week, we should be able to look back and see how the macro picture evolved from Monday through Friday."*

Maintain a living weekly artifact (`reports/macro_program/weekly/[week-start-date]_HEATMAP.md`) summarizing, for all eight currencies simultaneously: the current state across growth/inflation/labor/policy-expectations/risk-sentiment/commodity-exposure (the same six dimensions already tracked in `macro_state_history.csv`, §0.6.19 — this heatmap is a synthesized, human-readable view over that existing data, not a new parallel state model); and the week's own important upcoming catalysts (drawn from §0.6.32's own calendar). Update it in place as new primary-source evidence arrives through the week — by Friday, the file's own explicit "what changed this week" section (mirroring §0.6.17's own daily "what changed since the prior day") should make the week's own evolution reconstructable.

**The heatmap must clearly distinguish four genuinely different kinds of content, never blended**: confirmed evidence (what has actually been observed, sourced, per §0.6.9); current interpretation (what that evidence implies for a given dimension, per §0.6.4's own four-layer discipline); upcoming-event anticipation (§0.6.32/§0.6.33's own pre-release leans); and unresolved uncertainty (disclosed openly, per §0.6.13, never smoothed into a false confidence). **A currency must never appear strong or weak merely because more evidence rows happen to have accumulated for it** — row count is a function of how much has been published and how much research attention a currency received that week, not a measure of genuine strength; the heatmap's own currency-state judgments must trace back to the actual direction and weight of the evidence, exactly as the underlying macro-state-history already requires (§0.6.19), never to volume alone. **The week is also the natural place to make multi-day reinforcement visible (§0.6.35's own streak-tracking discipline)**: a currency reinforced in the same direction across most or all of the week reads differently from one that flipped direction mid-week even if both show the same label by Friday — the heatmap's own "what changed this week" section should distinguish sustained reinforcement from a reversed or genuinely choppy week, not only state Friday's own final position.

## 0.6.35 The daily currency-strength/weakness map

**Owner-directed addition (2026-09-16)**, elevating what §0.6.17's own daily-workflow item (4) already required in outline ("a currency ranking from strongest to weakest, based on evidence") into its own explicit, standing deliverable: *"given everything we know today, which currencies currently have the strongest and weakest macro evidence, and why?"*

This is not a new state model — it is a daily-cadence, evidence-explained rendering of the same currency states already maintained in `macro_state_history.csv` (§0.6.19), answering the practical question above directly and showing its own work. **It must not be a political-style ranking or an arbitrary score** (§0.6.16's own "is a numeric score actually useful" caution applies directly — do not manufacture one merely to produce an ordering). Where the evidence is genuinely mixed for a currency, the map says so explicitly rather than forcing it into a clean rank; where two currencies are genuinely similar, the map does not manufacture a difference between them merely to produce a strict ordering — ties, and "insufficiently differentiated," are both legitimate outputs.

**The daily map must show what changed since the previous day**, not merely restate the current state — e.g. "a new inflation release strengthened the inflation case for CAD, while a weak employment release simultaneously weakened CAD's own labor-market case" (the two moving in different directions on the same day, for the same currency, is exactly the kind of thing the four-layer discipline (§0.6.4) exists to keep visible rather than netted into one misleading delta). This is functionally the daily-workflow's own items (4) and (9) (§0.6.17), now formalized as their own explicit joint deliverable rather than two list items inside a longer report — §0.6.17 is updated below to point here rather than duplicate this specification.

**Track sustained, multi-day reinforcement explicitly, not only the single-day delta (owner-directed sharpening, 2026-09-17)**: *"A currency that continues to receive strengthening information over several days may become increasingly important, while another currency may gradually weaken as negative information accumulates... one currency has been strengthening for several days while another has been weakening, with new information continuing to reinforce that difference."* A single day's own delta and a multi-day, repeatedly-reinforced trend are not the same kind of evidence, and the daily map must distinguish them rather than treating every day's own change as an equally-weighted, independent event. Concretely: for each currency and each of the six dimensions (§0.6.2), track how many consecutive research days have shown same-directional evidence (strengthening, weakening, or genuinely mixed/no-change) — a currency on, say, its fourth consecutive day of hawkish-reinforcing evidence is a materially different, and generally more significant, situation than one currency's own single-day hawkish surprise, even if both currencies show a "positive" label on a given day taken in isolation. Surface this streak explicitly in the daily map's own output (e.g. "GBP: hawkish-reinforcing for 4 consecutive days" alongside, not instead of, the single-day delta) — this is a genuinely different, complementary signal to the day-over-day change already required above, not a replacement for it. This does not change how `macro_state_history.csv` itself is written (still one REPLACE-per-day row, §0.6.19) — the streak is a derived view computed FROM that history when the daily map is built, not a new field forced into the underlying ledger.

## 0.6.36 The daily pair-watchlist

**Owner-directed addition (2026-09-16)**: *"once the currency states are sufficiently developed, construct a daily pair-watchlist from the relative differences between currencies... the purpose is not yet to say buy or sell... which currency pairs currently have enough macro divergence to deserve technical attention today?"*

This is the operational, daily-cadence deliverable that §0.6.18 (currency-relative comparison without premature trade conversion) and §0.6.23 (pair selection, Phase 3) already establish the METHOD for — this section names the concrete artifact. Build it from the daily currency map (§0.6.35): where two currencies show a meaningful, evidence-supported divergence (not merely a different label, but a genuine difference in the weight and direction of accumulated evidence), the corresponding pair enters the watchlist. **A pair enters the watchlist only when the underlying divergence is actually supported by evidence** — if both currencies are broadly strong, both broadly weak, or the evidence is too mixed on one or both sides, the pair is explicitly marked **no clear macro divergence** rather than forced onto the list to keep it populated.

**This is explicitly a filtering stage, not a trading signal** — it narrows the universe of pairs worth the next layer of research attention (technical setup search, §0.6.38) from "all supported pairs" to "pairs with a live, evidence-backed macro reason to look closer today." §0.6.18's own standing prohibition applies without exception: appearing on this watchlist never means "buy" or "sell," only "this pair currently has a macro reason to deserve technical attention" — the eventual trading conclusion, if any, is a Phase 3 question requiring its own full validation (§0.6.20), entirely independent of whether the macro divergence itself is real.

This is a dedicated daily file (`reports/macro_program/daily/[date]_PAIR_WATCHLIST.md`), produced alongside (not instead of) the existing daily report (§0.6.17), or as a clearly-delineated section within it.

## 0.6.37 The event-validation ledger

**Owner-directed addition (2026-09-16)**: *"once a CPI, NFP, GDP, central-bank decision, or other important release occurs, create a separate validation record: pre-release anticipation → actual result → match/mismatch → explanation of any divergence... over time, this creates an empirical record showing whether the framework is actually capable of anticipating economic and policy outcomes."*

This operationalizes, as a concrete, standing artifact populated as events actually resolve, what §0.6.20's own Phase 2 (2a) and §0.6.21 already specify as a *future* validation methodology — the two are the same underlying test, not two different things; this section makes clear that the raw material for that test should be captured **the moment each tracked event resolves**, not retroactively reconstructed once Phase 1 is formally declared complete. Capturing this data as it happens costs nothing and loses nothing if Phase 1 is still in progress elsewhere; *failing* to capture it as it happens is not recoverable once a frozen pre-release anticipation (§0.6.33) is sitting there with no matching outcome ever recorded against it.

**For every tracked release, once genuinely confirmed** (per the primary-source-first, cross-check-before-trust discipline this program has already twice needed at maximum stakes for the exact same FOMC decision — treat that discipline as doubly reinforced by direct experience, not merely theoretical): record the frozen pre-release anticipation (§0.6.33, referenced by its own record, never re-derived from memory); the actual, confirmed result (relative to consensus, per §0.6.12 — not the raw number in isolation); a match/mismatch classification; and, **only using information that was genuinely available before the release** (§0.6.22's own anti-hindsight discipline applies with full force here — this is precisely the place hindsight contamination would be most tempting and most damaging), an explanation of any divergence considering things such as the consensus figure itself, prior expectations, central-bank guidance, data revisions, and other pre-release-knowable context. **Never use the outcome itself, or post-outcome commentary, to make the original anticipation look better or worse than it genuinely was** — the explanation is about why the pre-release evidence pointed where it did, not a post-hoc rationalization dressed up as one.

This is a dedicated, append-only file (`reports/macro_program/EVENT_VALIDATION_LEDGER.csv`, schema: `validation_id, release_id, currency, release_type, release_date, frozen_anticipation, actual_result_vs_consensus, match_or_mismatch, explanation, logged_by_date`). Over time this file is the actual evidence for or against §0.6.21's own naive-baseline comparison — a beautiful-looking evidence ledger and a well-populated pre-release-anticipation log still do not constitute a Phase 1 pass (§0.6.21, unchanged) until this ledger shows the accumulated comparison genuinely beating consensus-only more often than not, exactly the probabilistic ("we don't have to be always 100% correct," §0.6.31) standard already governing this entire program.

## 0.6.38 The macro-to-technical research pipeline, stage-by-stage auditability, and the progressive validation chain

**Owner-directed addition (2026-09-16)**, tying together the layers added above (§0.6.32-§0.6.37) into a single explicit pipeline and reaffirming that each link must independently earn its own place before being trusted by the next: *"the eventual purpose of the macro framework is not to replace technical analysis. It is to provide a dynamically informed filter for where technical research should be concentrated... each link must earn its place through evidence. A good weekly heatmap does not automatically mean the currency map is predictive... the program should therefore build the system progressively, validating each layer before treating it as useful for the next layer."*

**The full intended pipeline, restated concretely with this program's own now-complete vocabulary**: global macro evidence (§0.6.9's own evidence ledger) → the weekly macro heatmap (§0.6.34) → the daily currency map (§0.6.35) → relative currency divergence (§0.6.18) → the daily pair-watchlist (§0.6.36) → technical setup search → technical entry/stop/target research → independent validation. The first five stages are what this program's own §0.6 has always been about and are now fully specified above; the final three stages are **explicitly future work**, entered only once the macro layers preceding them have themselves cleared Phase 1/Phase 2 (§0.6.20) — naming this pipeline does not authorize skipping ahead to technical research merely because it is now named. When that future work does begin, it must not blindly test technical setups across every possible pair (this program's own prior FX_H1-FX_H38 chapter already showed the limits of that approach, §0.6.0) — it should specifically investigate whether technical structures behave differently under a documented, evidence-backed macro divergence (e.g. "does a specific structure on USD/CAD — at whatever timeframe the mechanism itself implies, intraday or otherwise, per Sec 2's own v1.9 reversal — behave differently when the pair is on the watchlist for a genuine macro reason, versus when it is not") — and that technical relationship must itself be independently tested (§9's own general relative-value discipline, §33-§43's own structural-level/event-response families), never assumed merely because the macro case looks convincing on its own.

**Keep the macro-direction / policy-outcome / market-reaction distinction absolute at every stage of this pipeline — restating and cross-referencing, not replacing, §0.6.4's own four-layer discipline and §0.6.20's own (2b) five-outcome taxonomy.** Three genuinely separate questions must never be collapsed into one: what does the economic evidence suggest (§0.6.2's own evolving currency state); what is the likely policy/release outcome (§0.6.3's own stronger/weaker/in-line/insufficient-evidence classification); and how does the market actually react (§0.6.20's own (2b), a genuinely separate empirical question). **This program now has a real, lived example of exactly why this separation matters, not merely a hypothetical one**: RBNZ delivered a real, confirmed hike on Sept 2, 2026 — the policy action itself was correctly in the anticipated hawkish direction — yet NZD *weakened* on the news, because the accompanying forward guidance was softer than the market expected. A framework that collapsed "hawkish action" directly into "currency up" would have been wrong about the market reaction despite being right about the policy call; keeping the layers separate is what let this program record both facts accurately rather than either forcing a false consistency or discarding the episode as confusing. **The macro map, at every stage, must never silently convert a macro conclusion into a trading direction** (§0.6.18's own standing prohibition, restated here as it applies across the whole pipeline, not only at the currency-comparison stage).

**Every stage of this pipeline must remain independently auditable, with nothing from a later stage permitted to contaminate an earlier one.** Six genuinely distinct kinds of content, each traceable back to its own source: **evidence** (what was actually observed, and from which source — §0.6.9); **interpretation** (what that evidence implies for a given macro dimension — §0.6.4); **anticipation** (what is currently expected for an upcoming release or decision — §0.6.32/§0.6.33); **market observation** (what the market actually did — §0.6.20's own (2b), entirely separate from anticipation); **technical hypothesis** (is there a technical setup worth testing under a documented macro condition — future work, per this section's own pipeline); and **trading conclusion** (does the complete, combined chain survive rigorous, costed, out-of-sample testing — §0.6.20's own Phase 3, §52-§53's own cost discipline). A later stage may be *informed by* an earlier one but must never be allowed to retroactively reshape it — this is the same discipline the freeze rule (§0.6.33) already enforces for pre-release anticipations specifically, generalized here to the entire pipeline.

**The end goal, restated to include the newly-specified layers, remains exactly what §0.6.20 already governs — a chain that must earn its own way forward one validated link at a time, never assumed**: fresh primary information → a better-understood current macro state → useful anticipation of upcoming economic/policy information → identifiable relative currency divergence → a focused daily pair universe → technical setups worth investigating → a demonstrable, independently validated trading edge. A good weekly heatmap does not by itself mean the currency map is predictive; a good currency map does not by itself mean a watchlisted pair will move as expected; a good macro direction does not by itself produce a profitable technical entry. Each link is tested and earns its place before the next is trusted — exactly §0.6.20's own phase-gate discipline, now with each intermediate deliverable named concretely enough to actually check.

## 0.6.39 Look beneath the headline release — underlying inputs and the participant-belief-formation lens

**Owner-directed sharpening (2026-09-17)**, given as a detailed restatement of this program's own central purpose: *"People who prepare economic releases such as CPI, NFP, GDP, and other statistics do not simply wait for the final number to appear. Those measurements are built from underlying data and information that becomes available beforehand... The research is therefore interested in identifying those underlying inputs and understanding how they contribute to the eventual change in expectations and currency behavior."* And, stated even more directly: *"the deeper research question is almost like putting ourselves in the position of the people and processes that are constantly forming views about the economy and currencies. What information are they seeing? What changes their expectations? Which pieces of information matter more than others? What causes attention to shift from one currency to another?"*

This sharpens, rather than replaces, §0.6.6's own existing instruction to catalog useful leading/coincident/lagging indicators for each major release (ADP/claims/JOLTS for NFP, and so on) — §0.6.6 names WHICH indicators exist; this section states WHY that matters and how far to take it. Not as a fixed checklist of a few named proxy series, but as the **standing default lens for this entire program**: every headline economic measurement is itself the end product of a chain of underlying, earlier-available information — component data, survey inputs, administrative records, regional/sectoral signals, forecaster methodology — that the people who eventually produce and respond to that number were already watching before it existed in final form.

**Concretely**: treat every piece of evidence gathered under this program (§0.6.9's own evidence ledger) not only as a fact about the economy, but as a candidate answer to *"what would a forecaster, analyst, central-bank official, or market participant currently forming a view about this currency actually be looking at right now?"* This reframes several already-established disciplines as instances of one underlying idea, rather than separate rules: §0.6.6's own leading-indicator cataloging; §0.6.16's own central-bank reaction-function tracking (a central bank's own policy view is itself a downstream product of the same underlying information); and §0.6.31's own publication-lag discipline (a lagged report like COT is itself downstream of the information that caused the underlying position change, per §0.6.40 below).

Practically: when a headline release approaches, do not wait passively for pre-release evidence to simply accumulate — actively ask, for each new item logged, what layer of the eventual picture it feeds. Is this a raw underlying input a forecaster would use directly, a synthesized expectation already one step removed from the raw data, or the eventual official output itself? Disclose that layer explicitly rather than treating all evidence as equally "close to the source." An underlying wage-cost/hiring signal that will eventually feed into a jobs report is structurally different, and often more genuinely leading, evidence than an economist's own forecast number built partly from that same signal — both are valuable, but they are not the same distance from the eventual outcome, and conflating them understates how much of the picture can genuinely be seen before the headline number exists at all.

## 0.6.40 Positioning data (COT and beyond) as a lagging reflection of the underlying information process, not a standalone signal

**Owner-directed sharpening (2026-09-17)**, extending §0.6.31's own publication-lag discipline with a genuinely new causal layer: *"the research is interested in understanding the information and developments that could help explain or anticipate changes in positioning before the published report eventually shows them... because even those who are positioning are doing so because of the information they keep getting as the days come, right? The raw data, raw news, daily announcements and others... because of seeing that they change their understanding and think something might happen in the future, so let's buy or sell this currency so that it will not cost us too much when we want to pay our workers... then position based on the information they keep getting."*

§0.6.31 already established the mechanical discipline for COT and similarly publication-lagged sources (dual-date disclosure, mandatory recurring accumulation, outcome-scored validation) — this section adds the causal reasoning that makes such data genuinely useful rather than merely disclosed-as-stale. **A COT report is not a primary fact about the future — it is itself a lagging, aggregated OUTPUT of many individual participants (hedgers, corporates managing real payroll/input-cost exposure exactly as the owner's own example describes, leveraged funds, asset managers) who already reacted to raw information as it arrived, days or weeks before the report reveals what they did.** Treating the published report as the signal is treating the shadow, not the object casting it.

**The research question this reframes**: instead of asking only "what does the current COT reading imply," also ask "what raw information — the same kind of evidence already being gathered under §0.6.9/§0.6.39 — would plausibly have caused the kind of position change a report like this eventually reveals, and can that same underlying information be identified and tracked BEFORE the next report confirms it?" This does not change §0.6.31's own mechanical rules (dual-date disclosure, never treating a lagged reading as "now," mandatory recurring accumulation) — it adds a further, genuinely distinct research question on top of them: whether the SAME underlying evidence stream that plausibly drove a positioning shift can itself be identified early enough to anticipate the next report's own direction, rather than only accumulating the report's own trend after each new lagged reading arrives. Where a plausible causal link between already-logged evidence and a subsequent positioning shift is found, log it explicitly (which evidence, which currency, which plausible mechanism) and — per this program's own standing discipline against overclaiming (§0.6.21's "beat a naive baseline, not be perfect") — treat it as a hypothesis to track and score against future positioning reports, never as an assumed-true mechanism.

This generalizes beyond COT to any comparable derived/lagging series this program uses or discovers: anything that is itself the aggregated, delayed output of other market participants' own decisions (not a raw primary fact about the economy) is a candidate for this same treatment — ask what informed it, not only what it implies.

## 0.6.41 The announcement is not the beginning of the opportunity

**Owner-directed sharpening (2026-09-17)**, restated here as its own explicit, standing principle because it is the single clearest expression of why this program exists: *"The main idea of this research is not to wait for an economic announcement and then try to trade the immediate reaction. By the time CPI, NFP, GDP, or a central-bank decision is officially released, a large part of the information may already be reflected in the market price... An economic announcement does not represent the beginning of the opportunity. It is often simply another piece of information entering an already evolving process. If the market has been gradually anticipating a particular outcome for days, the official announcement may contain little new information."*

This is not a new rule — it is the plainest possible restatement of what §0.6.1's own central research question, §0.6.10's own evidence-accumulation-not-one-shot-forecasting philosophy, and §0.6.20's own five-outcome taxonomy (specifically outcome (B): "the evidence strengthens and price immediately, fully adjusts — probably not exploitable") have already been building toward. Stated directly: **the release itself is usually the least informative moment in the whole process, not the most.** Everything this program's own daily workflow does — building the evidence ledger, tracking the upcoming-release calendar (§0.6.32), maintaining a timestamped pre-release anticipation (§0.6.33), the weekly heatmap and daily currency map (§0.6.34/§0.6.35) — exists specifically to be positioned BEFORE that moment, not to react to it. **A day in which no headline release occurs at all is not a quiet day for this research — it is very often the more important kind of day, because it is when the underlying information landscape is actually shifting, while nothing yet forces the market to fully reprice.**

This has a concrete implication for how research effort is allocated, restated from the standing dynamic-loop discipline (§0.6.29): do not let the presence or absence of a scheduled release on a given day determine how much research effort that day receives. A day with no major calendar event can still carry the most economically important new evidence of the week, and must be searched with the same rigor as a decision day, not treated as a lull.

## 0.6.42 Full-fidelity historical reconstruction of the evolving information environment

**Owner-directed sharpening (2026-09-17)**, extending and made more ambitious than §0.6.20's own existing Phase 2(a) description: *"The historical research is therefore important because it can eventually show whether this continuously updated process actually worked in the past. The goal would not simply be to look at old releases and claim that the framework could have predicted them. The entire information environment would need to be reconstructed as it existed at the time, using only information that was genuinely available then. The evolving currency states could then be followed day by day, allowing the research to examine whether the framework would have identified strengthening and weakening currencies before the major outcomes became obvious."*

**This is a meaningfully more ambitious exercise than reconstructing isolated pre-release anticipations for a list of past events one at a time (the narrower, event-by-event version of Phase 2(a) already described at §0.6.20).** The full version requires rebuilding, day by day across a genuine historical window, the SAME kind of continuously-evolving evidence ledger and macro-state history this program already builds in real time (§0.6.9/§0.6.19) — not merely "what did we expect ahead of each release," but the full trajectory of relative currency strength and weakness as it would genuinely have been visible at each point along the way, exactly as the live daily workflow (§0.6.17) already does going forward. Isolated event-level pre-release reconstruction remains a valid, smaller-scope instance of this same idea (and a reasonable place to start, since it is more tractable) — but the fuller historical exercise this section describes is the actual target: a continuous day-by-day reconstruction, not a series of disconnected snapshots.

**The binding practical constraint, disclosed honestly and not glossed over, is the same anti-hindsight risk already governed by §0.6.22 — but sharpened here because live web search makes it a genuinely harder problem for the past than for the present.** Searching for "what did people expect ahead of [a past event]" today returns results contaminated by everything published after that event — retrospectives, revised consensus figures, hindsight explanations — in a way that a genuinely real-time search (where the future has not yet been indexed) does not suffer from. **Mitigation, to be applied without exception**: for each historical evidence item, actively seek a source that is itself DATED BEFORE the event or period it bears on (a preview article, a dated forecast, a survey release with its own clear publication date) — exactly the same dated-evidence discipline this program already applies in real time (§0.6.8) — never a retrospective summary describing what "was expected," however convenient. Where a genuinely dated pre-event source cannot be found for a specific historical item, that item is marked explicitly as unreliable for reconstruction and excluded from the historical evidence base, rather than approximated from hindsight-contaminated content. A historical reconstruction built from a smaller number of genuinely-dated sources is more trustworthy than a denser one built partly from hindsight — the same standing preference this program has always had for honest gaps over fabricated completeness (§0.5.5).

**Success criteria for this exercise mirror §0.6.20's own Phase 1/Phase 2 gates exactly, applied retrospectively**: does the reconstructed day-by-day currency state history, built only from genuinely-dated-before evidence, show identifiable strengthening/weakening trends ahead of the major outcomes that later confirmed them; does that reconstructed process beat a naive consensus-only baseline (§0.6.21) when checked against the real historical outcomes; and does this hold across genuinely different historical periods and regimes, not just one convenient window. This work is explicitly still Phase 1/Phase 2 validation work under the existing phase-gate discipline (§0.6.20) — it does not on its own authorize skipping ahead to Phase 3 (entry/execution) merely because more historical data has been gathered.

## 0.6.43 The main research question, restated precisely — and the explicit boundary between the accumulated-state framework and event-level surprise testing

**Owner-directed clarification (2026-09-19)**, given in full after being asked directly how the price-impact-phase work (FX_H39-44) was actually going, and after the owner reviewed that answer: *"The research should not focus on treating each economic announcement as an individual trading signal. Instead, it should build a continuously evolving fundamental picture for each currency... A single CPI, GDP, employment, or central-bank announcement should not independently determine what we do. It should add to, reduce, or leave unchanged the existing assessment of the currency."* And, stated as the architecture directly: *"Accumulated fundamental evidence → evolving currency states → relative strength/weakness → candidate currency pairs → technical setup → trade entry and risk management."* And, naming the distinction explicitly: *"This is different from testing whether an individual NFP, CPI, GDP, or Fed surprise directly predicts the next few hours of FX returns. Those event-level tests can still be useful as components of the research, but they do not represent the complete strategy we are trying to build."*

**This does not introduce a new architecture — every stage of it is already specified elsewhere in this document, and this section exists to say that plainly, cross-reference each stage precisely, and then draw one boundary that was genuinely missing.** Accumulated fundamental evidence = the evidence ledger (§0.6.9). Evolving currency states = the six-dimension macro-state model, updated (never restarted) as new evidence arrives (§0.6.2/§0.6.19) via the standing per-pass loop that already asks, for every new item, which currency and dimension it affects and whether it strengthens, weakens, or leaves the existing view unchanged (§0.6.29 — this is the concrete mechanism implementing exactly the update-not-restart discipline this section restates, not a new procedure alongside it). Relative strength/weakness = currency-relative comparison without premature trade conversion (§0.6.18), rendered daily (§0.6.35) and weekly (§0.6.34), including explicit multi-day-reinforcement tracking so a currency reinforced for several consecutive days reads differently from a single-day surprise even under the same label (§0.6.35's own streak discipline, already built for exactly this reason). Candidate currency pairs = the daily pair-watchlist, entered only where a genuine, evidence-backed divergence exists (§0.6.36). Technical setup, trade entry and risk management = explicitly **future work**, entered only once the macro layers preceding them have earned their own way there (§0.6.20's phase gates, §0.6.38's own pipeline and its own explicit "these three stages are future work" statement). **The one point genuinely sharpened here, not merely re-said**: relative strength and weakness are not events — they are a continuously-evolving STATE, and that state can exist, persist, and change even on a day with no scheduled release at all, exactly as §0.6.41 already states ("a day with no headline release occurs at all is not a quiet day for this research") — restated now because the owner returned to this same point independently and it is worth being unmistakable rather than merely present forty sections back: *"If yesterday's information already made USD relatively strong and JPY relatively weak, that relationship can still exist today even if there are no scheduled releases."* Risk sentiment, commodity developments, geopolitical developments, and central-bank expectations are each, per this same logic, further EVIDENCE that updates the existing currency states (§0.6.14/§0.6.15/§0.6.16) — never an automatic trading rule triggered on their own, exactly as §0.6.14 already requires ("do not hardcode simplistic rules").

**The main research question, stated precisely, replacing the narrower framing at the top of §0.6.1 as the primary formulation going forward (§0.6.1 itself is not deleted — it remains valid and is the specific sub-question of how early a SPECIFIC release's own surprise becomes detectable, which is still a real and useful question, just no longer the headline one)**: *whether this continuously updated macro-information framework can reliably identify meaningful relative currency strength and weakness before or while those relationships become visible in price, and whether that information provides a useful directional filter for a separate technical entry system.* Not whether any single announcement predicts price. Not whether the framework predicts every release correctly. Whether the accumulated, multi-dimensional, continuously-updated picture correctly identifies *what currencies and what directions are worth looking at*, leaving technical analysis, entirely separately and only once validated on its own terms, to determine *when and how to enter* — and if the macro framework identifies a strong-versus-weak relationship but no valid technical setup exists, there is no trade; the macro layer is a filter, never a signal, exactly as §0.6.18/§0.6.36 already require.

**The explicit boundary, stated directly because recent work blurred it**: event-level surprise-vs-price tests — this program's own FX_H27/H28/H38 (COT positioning vs. price), FX_H29 (DXY vs. price), FX_H30 (VIX-regime conditioning), FX_H39-42 (COT/DXY conditioning of already-established technical patterns), and FX_H44 (NFP surprise vs. price, run 2026-09-18) — are legitimate, informative **component research**, each one a genuine, honestly-reported finding in its own right (see `reports/RESEARCH_LEDGER.md` for each). **None of them is, or was ever intended to be, a test of the main research question above, and none of their results — NULL or otherwise — constitutes evidence for or against whether the accumulated-state framework itself has value.** A single NFP surprise failing to move price in the next four hours (FX_H44's own honest result) says nothing about whether five converging days of accumulated evidence correctly identified USD as strengthening ahead of that release — those are different questions, tested with different constructions, and answering one does not answer the other. **A disclosed self-correction, not a retraction**: FX_H44's own pre-registration (`reports/RESEARCH_LEDGER.md`) described itself as "the actual thing" this program's price-impact phase should be testing — an overstatement, corrected here. FX_H44's own result stands exactly as reported (a genuine, well-verified null on NFP-surprise-to-price at 15m-4h horizons); what changes is only how that result is understood — as one component data point about a single release type, not as a verdict on the framework this section restates.

**What actually tests the main research question, and the honest state of that test as of this writing: not yet run, for a genuine, disclosed reason.** The real test is §0.6.20/§0.6.21's own naive-baseline comparison — does the accumulated framework's own day-by-day classification of relative currency strength/weakness beat a naive consensus-only baseline, checked against real historical outcomes. This requires a genuine historical record of the accumulated state, evolving day by day, which currently does not exist at sufficient length: the live daily-tracking framework (`reports/macro_program/`) has been running since 2026-09-13, roughly a week — far too short a history for any trustworthy comparison. **Two honest paths to actually answering the main research question, neither yet started**: (a) let the live framework keep accumulating real daily history over weeks and months, the slow but simplest path; (b) the full-fidelity historical reconstruction already specified at §0.6.42, rebuilding the same day-by-day evolving state across a genuine historical window using only genuinely-dated-before evidence — the faster but far more labor-intensive path. Event-level component tests (FX_H39-44 and any future ones in the same family) remain worth running in the meantime — they are genuine, useful research in their own right, and may surface mechanisms the main framework can later incorporate — but they are not a substitute for, and must never be reported as though they were, progress toward the main research question itself.

---

# 0.8 MACRO/FUNDAMENTAL-FIRST REACTIVATION (v2.0, 2026-09-26) — GOVERNING SECTION

**Owner-directed, 2026-09-26.** This section supersedes §0.7.7 and the v1.19 'quantitative primary / §0.6 paused' status. It reactivates §0.6 and places macro/fundamentals at the front of the research sequence. §0.6 (method, evidence ledger, phase gates, anti-hindsight rules) stays in force as the *method*; this section adds the broader architecture.

**0.8.1 Nature.** A macro-first FX research program: not event trading, not headline collection, not indicator-first. Every candidate must trace: economic theory → mechanism → measurable variables → PIT currency state → relative state → price response → tradable opportunity → execution/cost.

**0.8.2 Universe.** All eight: USD, EUR, GBP, JPY, CHF, CAD, AUD, NZD. Currency-specific structural investigation for each (central bank, growth/inflation/labour, unique exposures: JPY carry/funding/intervention; CHF safe-haven/SNB; CAD oil/US; AUD China/iron ore; NZD dairy/China; EUR fragmentation/energy; GBP fiscal credibility/productivity; USD reserve/safe-haven/dollar funding). No identical model for all currencies; no equal weights; no weight optimisation.

**0.8.3 Fundamental state.** 14 dimensions per currency (growth, inflation, labour, monetary policy, rate expectations, fiscal, external balance, terms of trade, commodity exposure, risk sensitivity, capital/portfolio flows, valuation, financial conditions, structural) — defined in `FX_FUNDAMENTAL_STATE_SPEC.md`. State is continuous and daily: it persists on non-release days and is updated (never restarted) by evidence. Relative currency state = A−B differences per dimension; a ranking is descriptive, never a signal by itself.

**0.8.4 Point-in-time discipline (absolute).** Record release timestamps, vintages and revisions; use only information public at the time; never back-fill later revisions; missing data is `unknown`, not zero. Source hierarchy: central banks, national statistics, Eurostat, BIS, IMF, OECD, then market-priced series. COT is lagged context, not current fundamental information. Expectation chain: Actual vs Expected vs Surprise vs Revision vs Policy implication vs Change in expected rates vs Currency response. Do not assume positive surprise = stronger currency, or higher rates = stronger currency; the sign is tested, not assumed.

**0.8.5 Three-way separation.** Economic truth ≠ empirical relationship ≠ tradable edge. Report each separately. The model map records the known empirical weakness of every model (Meese-Rogoff; Rossi 2013; Engel 2016) — theory is a hypothesis generator, not proof.

**0.8.6 Research order.** (1) `FX_MACRO_MODEL_MAP.md` (done); (2) `FX_FUNDAMENTAL_STATE_SPEC.md` (done); (3) this RESEARCH_RULES.md update (done); (4) historical framework: acquire data, determine PIT availability, construct historical states, dev/validation split (dev 2015-20 / val 2021-25 unchanged), test relative/divergence states against subsequent FX behaviour with the horizon discovered empirically; (5) only then add price/regime info (volatility, range, liquidity, FX_H52 magnitude), then technical execution (entry/stop/exit/hold), then costs. No new large backtest before (1)-(3) exist.

**0.8.7 Standards.** Mechanism first; expected direction stated before results; information timestamp recorded; dev/validation; year-by-year; parameter/definition neighbours; measured (real-spread) costs; record negatives; a hypothesis modified after results is logged as a NEW hypothesis; no search-until-pass, no retuning failures, no confusing plausibility with tradability.

**0.8.8 Success.** A stable, out-of-sample, cost-surviving, point-in-time fundamental relationship. If none exists, report that honestly.

**0.8.9 Reuse.** Reuse `reports/macro_program/` (evidence ledger, currency/release maps, source registry, phase gates, daily workflow), `reports/historical_reconstruction/` (USD 2015-2024 reconstructions and their honest mixed/negative results), the verified primary-source catalog of the archived v18 program, the sibling MNQ project's owned market-priced series (DFII10, DGS2/10, VIX, VXV, DTWEXBGS, GVZ, oil, COT), and the FX corpus/cost machinery. Prior findings are context, not proof for the new framework.

# 0.7 THE STRATEGY DISCOVERY TRACK — ACTIVE-PRIORITY REDIRECT (v1.17, 2026-09-20)

## 0.7.0 Why this section exists, and what changes

**Owner-directed redirect, given in full after reviewing §0.6's own historical-reconstruction chain through its most rigorous test (the labor-level holdout, v1.16) and asking directly "but anything we are achieving? give me the status and honest."** The honest answer, given and accepted before this section was written: six increasingly rigorous tests on USD (pilot → year-by-year replication → regime test → robustness sweep → diagnostic decomposition → frozen out-of-sample holdout) progressively showed that what looked like a real signal in 2023-2024 does not generalize — the holdout on 2015-2018 produced one correct significant year, one wrong significant year, and silence elsewhere. **This is a genuine, valuable negative-to-mixed result for the macro-state directional mechanism specifically, not a failure of rigor** — the program correctly did not fool itself when the early pilot looked exciting, and that is real value. But it is not progress toward a working strategy, and repeating the same kind of test on a different currency (EUR) would very likely reproduce the same shape rather than a different answer, since the mechanism itself — not the currency — is what did not hold up.

**The owner's own diagnosis and redirect, given in full, is the operating instruction for this section**: *"the important thing now is to change the search strategy, not just run more versions of the same idea... You've already learned something important: repeatedly trying to extract a directional edge from macro-state data is not producing one. So I would not respond by saying 'try another 100 macro indicators.'"* And, on the deeper diagnosis: *"If these repeatedly produce nulls, the conclusion shouldn't be 'we need to try harder.' It may be 'the particular information source we're testing isn't where the exploitable inefficiency is.'"*

**What changes**: §0.6 (the Macro Information / Pre-Release Pricing Research Program) is **paused, not closed** — mirroring exactly how §0.6.0 itself paused the FX_H-numbered technical track when §0.6 became active priority on 2026-09-13. Nothing in §0.6 is reopened, altered, or invalidated; `HRECON-USD-2023` and its five addenda stand exactly as recorded, and the live daily-evidence workflow (`reports/macro_program/`) may continue running in the background at low effort (it is nearly free to maintain and the two honest paths at §0.6.43 remain genuinely open for whenever this track resumes), but it is no longer where research effort is actively directed. **The active priority reverts to the FX_H-numbered mechanism-discovery track — §§1-111 of this same document — which was itself paused, not closed, at §0.5.14/§0.6.0.** That track already contains almost the entire operational framework this redirect calls for (§76 direction-vs-magnitude-vs-timing, §77 the scalp viability gate, §78 the edge→signal→entry→risk→exit ordering, §79 edge/signal/strategy separation, §80 mechanism families, §104 the strategy quality hierarchy) — it was not wrong or missing; it was simply not the section getting active attention. This §0.7 does not replace that framework — it sharpens exactly four things within it, per the owner's own explicit instructions below, and reactivates it as the standing priority.

## 0.7.1 Four sources of edge — stated explicitly, not left implicit in §76/§80

Every research direction under the reactivated FX_H track must now state explicitly which of these four it targets, before testing, not after:

1. **Directional edge** — *given X, is the next move more likely up or down?* This is §76's existing "Directional" category, and it is what both the pre-§0.6 FX_H1-26 work and the entire §0.6 macro-state program attacked almost exclusively. **Result so far, honestly: mostly null, on both fronts.** Do not make this the default target of a new screen merely because it is the most familiar framing.
2. **Conditional edge** — *under what specific market conditions does an otherwise-ordinary setup behave differently?* Not "does EUR/USD go up," but "does an already-known, ordinary setup (a breakout, a reversal, a session transition) behave measurably differently under volatility state, trend/range state, time of day, distance from a structural level, opening-range behavior, liquidity/volume conditions, previous-day structure, realized volatility, a compression→expansion transition, or an overnight→London/NY session handoff." This is §80's own mechanism-family list read as a conditioning framework rather than a list of standalone bets — §80.6/§80.7/§80.8 already point this direction; this item makes the conditioning explicit as its own first-class target, not merely a byproduct of testing a base mechanism.
3. **Magnitude/behavioral edge** — *after condition X, does price tend to travel at least Y before returning Z?* Direction need not be predictable for this to produce a strategy — §76's existing "Magnitude" category, now explicitly elevated to a co-equal target rather than treated as a consolation prize when a directional test fails. §77's own scalp-viability-gate machinery (MFE, MAE, target-before-stop probability, time-to-target, time-to-stop) is built exactly for testing this.
4. **Execution/microstructure edge** — *given a particular short-horizon configuration (a specific bar/tick pattern, an order-flow-adjacent proxy where genuinely available per §0.5.2/§108), is the next few minutes' price path measurably different from baseline?* The shortest-horizon member of the family, most relevant to the FX corpus's own 1-minute bid/ask granularity — genuinely testable on this project's own Dukascopy data without needing order-book depth this project does not have (§108's own disclosed data-availability inventory).

**Every Discovery-phase screen going forward states, in its own pre-registration or ledger entry, which of these four (or which combination) it targets — this is now a required ledger field alongside the existing ones at §0.5.12/§85.**

## 0.7.2 Stop requiring a directional probability above 50% before anything counts

**Owner-directed, explicit, and binding**: *"A profitable strategy doesn't necessarily need: 55% chance of going up. It could instead have: 48% winners, but winners are substantially larger than losers... The research should discover the distributional asymmetry first, then determine whether it can be converted into an execution rule."*

This requirement was never formally written into this document as a gate, but it was **effectively the default framing of nearly every screen run so far** — both FX_H1-26's own OHLC-pattern hunting and the entire §0.6 macro-state program asked, in one form or another, "is the currency/pair more likely to go up or down." §77 (the scalp viability gate) already lists directional probability as only ONE of sixteen factors, with MFE/MAE/target-before-stop-probability/expectancy carrying equal or greater weight — the machinery to do this correctly already exists in this document. What was missing was using it as the FIRST question asked of a new candidate, not a final check applied only after a directional-probability screen has already passed or failed.

**Standing instruction, effective immediately**: for every new Discovery-phase screen under the reactivated FX_H track, compute and report the full expectancy picture — `E[R]`, `P(MFE ≥ target before MAE ≥ stop)` for a reasonable illustrative target/stop pair (never optimized in advance, chosen only to make the distributional shape visible), `E[MFE]`, `E[MAE]`, and time-to-target/time-to-stop where meaningful — **before** asking whether the raw directional hit rate exceeds 50%. A candidate with a hit rate at or below 50% but a genuinely favorable MFE/MAE asymmetry is not a lesser finding than a directional hit-rate edge — it is a different, equally valid Tier of the strategy quality hierarchy (§104), evaluated on its own terms per §91 (economic significance) and §77 (the scalp viability gate), never discarded for failing a >50%-hit-rate bar this document never actually required in the first place.

## 0.7.3 Discovery/Search phases — Phase A (baseline), Phase B (conditional search), Phase C (expectancy)

This restates, as an explicit three-step operational sequence, discipline that already exists scattered across §58 (Discovery vs. Validation), §85-90 (the formal hypothesis pipeline), and §77 — made concrete because a scattered discipline is harder to actually follow day to day than a named sequence.

**Phase A — build the baseline, per instrument/pair, before searching for anything conditional.** For each pair in active scope (§1): unconditional win rate, average return, realized volatility, MAE, MFE, time-to-MFE, time-to-stop, session-by-session behavior, and realistic transaction costs (§52-§53). This establishes what "no edge" genuinely looks like on this specific corpus, so a later conditional finding can be judged against a real baseline rather than an assumed one. Where a genuinely comparable baseline has already been computed for a related screen, reuse it (§110's own reuse-over-rebuild discipline) rather than recomputing it from scratch every time.

**Phase B — search for conditional asymmetries, via pre-registered families, never via unconstrained search across thousands of parameter combinations.** The starting family list is §80's own ten mechanism families, read through the four price-structure/volatility/time/trend lenses the owner named explicitly — **price structure** (previous-day high/low, overnight high/low, opening range, range compression, breakout/rejection, gap, distance from VWAP, distance from prior close — most of these already have dedicated sections at §33-43); **volatility** (low/high realized volatility, expansion, contraction, ATR regime — §24-25); **time** (session, minute-of-session, day-of-week, first/last hour, London/NY overlap — §11-12); **trend** (persistent trend, mean-reversion environment, directional efficiency, consecutive same-direction bars — §30-32); and **economically-motivated interactions only** (structure × volatility, structure × session, trend × volatility — §0.5.11's own existing "interactions must be economically motivated, not blindly multiplied" rule applies unchanged and is the binding constraint here). **The critical rule, stated by the owner and already this document's own standing discipline (§0.7)/§87 hypothesis-freezing: we do not optimize the combination after seeing the results.** Each family gets a defined test plan, pre-registered before any result is seen, and survives only if it beats the Phase A baseline on the same terms.

**Phase C — for every candidate that survives Phase B, compute the full expectancy picture per §0.7.2 before asking about raw directional accuracy.** `E[R]`, `E[MFE]`, `E[MAE]`, `P(MFE ≥ target before MAE ≥ stop)`, and `T_target` — this is what §77's own scalp-viability gate already specifies; Phase C is simply the explicit instruction to run it on every surviving Phase B candidate as a matter of course, not as an occasional afterthought. A candidate that clears Phase C proceeds to the existing formal pipeline (§86-90: freezing, development, validation, replication) exactly as any other candidate always has — §0.7 changes what gets searched for and in what order, not the evidentiary bar a candidate must clear to be formally registered.

## 0.7.4 Discovery stays separate from trading — the explicit pipeline

Restates, as one explicit chain, discipline already present at §58/§78/§86-90/§104, given here because §78's own existing ASCII diagram stops at "EXIT ENGINEERING" without stating the boundary the owner named explicitly: *"raw market behavior → statistical anomaly → replication → robustness → economic/cost test → execution rule → only after all that: strategy."*

```text
raw market behavior
 ↓
statistical anomaly (Phase A/B/C above)
 ↓
replication (§68, §90 — different years/regimes/sessions)
 ↓
robustness (§64-65, §97 — reasonable parameter perturbation, regime robustness)
 ↓
economic/cost test (§52-53, §77, §91 — net of realistic costs, not merely gross)
 ↓
execution rule (§49-51 — entry timing, research-derived stops, exit engineering)
 ↓
STRATEGY
```

A finding that has not yet cleared every stage above it is exactly as valuable as it is — a real Discovery-phase result, per §71's own standing "null and partial results are valuable" discipline — and must never be reported or treated as a strategy until it has cleared the whole chain. This prevents the specific failure mode the owner named directly: "a beautiful backtest becomes the objective" instead of a validated finding.

## 0.7.5 Track S — where active search effort goes first

**Given the owner's own explicit preference stated for this redirect's counterpart discussion, and consistent with this project's own scope (§1: major FX pairs only — XAU/USD remains explicitly out of scope without separate owner direction, unchanged): active Phase A/B/C search under this reactivated track begins on EUR/USD and GBP/USD — this project's own most-developed pairs (§1, 7+ years of compiled bid/ask data each) — before extending to the other five majors.** This is a continuation of, not a departure from, this project's own existing pair-prioritization discipline (§1's own "initial priority" list), now applied under the Phase A/B/C sequence above rather than the single-mechanism-at-a-time FX_H-numbered style that produced FX_H1-44.

**Extended to the other five majors, owner-directed (2026-09-20), after FX_H45-53's own honest pattern was surfaced and the owner asked directly "but why nothing are we getting?"** Nine screens on EUR/USD+GBP/USD found five genuine, replicating statistical effects (FX_H45/47/49/50/52) — not a search-quality failure — but every directional one sits below the real spread cost on these two specific pairs (EUR/USD 0.41bp, GBP/USD 1.16bp pooled-average — among the tightest spreads of any tradable instrument, reflecting how efficiently-priced these two majors specifically are). **Diagnosis, given directly and accepted**: EUR/USD and GBP/USD are the most heavily-traded, most closely-arbitraged pairs in this project's own universe — small, real anomalies exist and replicate cleanly on them, but sit at or below the cost floor, consistent with competitive market-making pricing out exactly the patterns easiest to detect (the same theoretical account already documented in a sibling program's own book-grounded synthesis). **The owner's own chosen redirect**: re-test the already-verified, strongest-found mechanisms (FX_H45/47/49/50/52's own frozen constructions) on the remaining five majors — USD/JPY, AUD/USD, USD/CAD, USD/CHF, NZD/USD — where a similarly-sized real edge may actually clear cost, since these pairs' own spreads are wider relative to their own volatility. USD/JPY already has full 2015-2025 compiled data; AUD/USD, USD/CAD, USD/CHF, NZD/USD downloads kicked off the same session. Re-testing an already-frozen construction on a new pair is pair-transfer per §93, not a new hypothesis requiring fresh pre-registration boilerplate — but each pair's own result is reported independently and honestly, per §1's own standing "never assume a prior pair's result transfers" discipline, mirroring the already-established convention at FX_H5's own `pair_transfer_gbpusd` precedent.

**Do not respond to this redirect by generating another hundred macro indicators, nor by generating another hundred arbitrary OHLC patterns** (§0.5.3's own "mechanism-first, not pattern-first" discipline is unchanged and fully applies) — the four edge-source families at §0.7.1, tested through the Phase A/B/C sequence at §0.7.3, against the pre-registered family list at §80/§0.7.3, is the bounded search space. If several genuinely distinct families are tested through the full Phase A-C sequence and none survives, that is itself a valid, complete, reportable result (§0.6.20's own "may honestly fail at any phase" discipline, and §71, apply identically here) — not evidence to search harder within the same narrow space, but a genuine signal, exactly as the owner's own diagnosis states, to consider whether FX itself (as opposed to a specific information source or mechanism family within it) is where the exploitable inefficiency actually lives. That is a decision for a future session with a fuller record to review, not one to pre-empt here.

## 0.7.6 §0.5.14 (Current priority) superseded by this section

§0.5.14's own "Current priority" pointer, itself superseded once already by §0.6.0/§105 (2026-09-13, redirecting to the macro-info program), is now superseded again: the active priority is the reactivated FX_H-numbered Strategy Discovery track under this §0.7, not §0.6. Neither §0.5.14 nor §0.6.0's own pointer is deleted — both remain accurate historical record of what was prioritized and why at the time; this section states what is prioritized now.

## 0.7.7 Named explicitly: QUANTITATIVE, not FUNDAMENTAL — and this is a sustained commitment, not a one-round toggle (v1.19, 2026-09-20)

**Owner's own reconfirmation, given directly the same day this section's own parent redirect (§0.7.0-0.7.6) was written, after reviewing the first round of Phase A/B results (FX_H45-48)**: *"lets do the quantitative trading instead of fundamental trading or trying first fundamental... we are going to do the quantitative trading extensively, right?"* This is not a new decision — it is the same redirect already made at §0.7.0, now given its own explicit name and an explicit confirmation of scale and durability, both of which are worth stating directly rather than left implicit.

**The two approaches, named precisely, for use throughout the rest of this document and in every future research-planning conversation**: **QUANTITATIVE** = the FX_H-numbered track (§§1-111, §0.7) — price, volume, spread, and other directly market-observable data, tested via causal statistical construction, two-gate development/validation, replication, robustness, and realistic execution cost, per §§58-111's own full methodology. **FUNDAMENTAL** = §0.6 — economic releases, central-bank policy, and accumulated macro evidence, tested via the phase-gated evidence-framework-vs-naive-baseline comparison at §0.6.20-21.

**What "extensively" means as a standing instruction, not merely a mood**: §0.6 is not resumed by default between quantitative screens, is not alternated with on a fixed cadence, and is not treated as a fallback the moment a run of quantitative screens closes NULL or cost-rejected (exactly the outcome of the FX_H45-48 round that immediately preceded this reconfirmation — four honest closes, zero tradable candidates, and the owner's own explicit response was to commit further to quantitative work, not to pivot back to fundamental). A long run of NULL/cost-rejected quantitative results is handled the same way this document's own standing discipline already requires (§0.5.13, §71): a reason to search a different quantitative mechanism family or a different quantitative data source, not a reason to abandon the quantitative approach for the fundamental one. Resuming §0.6 requires the same kind of genuine, explicit, forward-looking owner decision that paused it — never a silent default reached for merely because a quantitative screen didn't work.

---

# 1. ACTIVE MARKET SCOPE

The primary universe should focus on liquid major FX pairs, but the universe is no longer capped at two (owner-directed, 2026-09-13, Sec 0.5.2 — "do for all major fx pairs, don't be limited to 2 only... if there are other pairs we can find edge where people don't go deeper into it, why not going there?"). EUR/USD and GBP/USD remain the primary, most-developed pairs (7 years of compiled Dukascopy 1-minute bid+ask data each, 19 years available back to 2003 if extended), but any of the pairs below may be downloaded and researched whenever a genuine mechanism motivates it — including a pair specifically BECAUSE it is less crowded/less-studied, per the owner's own explicit interest in edges other researchers may not have looked for as deeply.

Initial priority:

* EUR/USD
* GBP/USD
* USD/JPY
* AUD/USD
* USD/CAD
* USD/CHF
* NZD/USD

Crosses may be investigated later when justified by liquidity, data quality, and mechanism. Silver (XAG/USD) is also supported by this project's own downloader (`downloader/instruments.py`) though outside the FX mandate proper — not in scope without separate owner direction.

Expanding to a new pair is never itself a reopening of any other pair's own closed work (mirrors the sibling MNQ/XAU-USD program's own Sec II.13 reopening-policy discipline).

The research should prioritize:

1. liquidity;
2. reliable historical data;
3. meaningful transaction-cost assumptions;
4. stable market structure;
5. sufficient observations;
6. and the ability to execute the resulting strategy realistically.

---

# 2. EXECUTION TIMEFRAME — DETERMINED BY THE RESEARCH, NOT ASSUMED IN ADVANCE

**Owner-directed reversal (v1.9, 2026-09-17)**, given directly as part of a detailed restatement of this program's own central purpose: *"The technical side then becomes a separate layer. Once the macro picture identifies the currencies and pairs that deserve attention, technical research determines whether an actual opportunity exists. The technical side can determine the entry, stop, exit, timing, and other trading mechanics. There is no assumption in advance that the eventual strategy must be scalping, intraday, swing trading, or any other particular timeframe. The research itself should determine what works, if anything works at all."* This supersedes the original v1.0 "final deployable objective is intraday" requirement and its own v1.2 "up to 4 hours" relaxation — both preserved in the revision log below as historical record (§111), never silently rewritten.

**The current standing rule**: no holding-period timeframe — intraday, scalping, swing, multi-day, or anything else — is assumed, preferred, or ruled out in advance, for either the discovery stage or the final deployable strategy. The research itself determines what the natural, mechanism-implied holding period actually is, and the eventual deployable strategy is whatever timeframe survives full validation (§58's own Discovery-vs-Validation separation, §87-§90's own hypothesis-freezing/development/validation/replication discipline, and — for work under §0.6 — the phase-gate discipline at §0.6.20 and the full pipeline at §0.6.38), never a timeframe chosen in advance and searched for.

**What does NOT change, regardless of the eventual timeframe**:

* the execution process must be realistic and genuinely followable — a discovered mechanism whose own execution demands are not realistically actionable (attention, latency, monitoring) is not a deployable strategy at any timeframe, only a discovery-phase finding;
* no relying on information unavailable before entry — this project's own lookahead-control discipline (§57) applies identically whether the resulting hold is 5 minutes or 5 weeks;
* any position genuinely held overnight or across multiple days must be a DELIBERATE, tested, and disclosed feature of the strategy itself — never an accident of a signal firing late in a session with no exit plan, and never assumed safe merely because the discovery-phase mechanism happened to look interesting on a longer bar;
* realistic costs, net of whatever financing/rollover/overnight cost genuinely applies at the timeframe in question, still govern whether anything is deployable (§52-§53), exactly as before.

**If a genuine mechanism implies a multi-day or swing-style holding period, that is now a legitimate, directly deployable candidate in its own right** — not merely a clue pointing toward some earlier intraday transition that must be found instead. Asking "can the underlying mechanism reveal an earlier, shorter-horizon transition that could be traded before the larger move resolves?" remains a reasonable question when it is genuinely the more promising angle, but it is no longer the mandatory reframing of every longer-horizon finding — a multi-day macro-state relationship that itself survives full validation is itself a valid deployable strategy, exactly as a validated intraday one would be.

**Every Discovery-phase screen should therefore continue to state explicitly which timeframe(s) it uses for discovery/mechanism-identification and, separately, what holding period the resulting signal would actually imply if converted into a trade** (unchanged in practice from the superseded v1.2 wording) — the difference is that this statement is now a genuinely open research finding to be reported honestly, not a value to be minimized or engineered down toward "intraday" after the fact.

---

# 3. THINK LIKE A MARKET RESEARCHER, NOT A STRATEGY COLLECTOR

The research must treat FX as a dynamic adaptive system.

A useful conceptual model is:

```text
MARKET STATE
      ↓
EVENT / INFORMATION ARRIVAL
      ↓
PARTICIPANT INTERPRETATION
      ↓
ORDERING / POSITION ADJUSTMENT
      ↓
PRICE RESPONSE
      ↓
LIQUIDITY / VOLATILITY CHANGE
      ↓
NEW MARKET STATE
      ↓
WHAT BECOMES MORE LIKELY NOW?
      ↓
SECONDARY RESPONSE
      ↓
POSSIBLE DIRECTIONAL ASYMMETRY
      ↓
ENTRY
      ↓
RISK / INVALIDATION
      ↓
EXIT
```

Do not stop at:

```text
EVENT → RETURN
```

Ask:

```text
EVENT
→
WHAT CHANGED?
→
WHO MUST RESPOND?
→
HOW DO THEY RESPOND?
→
WHAT DOES THEIR RESPONSE CHANGE?
→
WHAT HAPPENS NEXT?
```

The research should increasingly focus on **transitions**, not static indicators.

---

# 4. NO FX BOOK IS THE RESEARCH AUTHORITY

There is no requirement to study a particular FX book before conducting research.

Do not invent a book-based research framework.

Do not pretend that a book supports a hypothesis when it does not.

The research may use:

* established financial-market knowledge;
* FX market microstructure knowledge;
* economic reasoning;
* monetary-policy reasoning;
* behavioral reasoning;
* statistical reasoning;
* mathematical reasoning;
* publicly documented market mechanics;
* empirical observations from the available data.

However:

> **General knowledge is a source of reasoning, not proof of an FX edge.**

Every proposed mechanism must ultimately be tested against actual data.

---

# 5. INDEPENDENT SYNTHESIS

The objective is to generate research questions independently.

Do not simply ask:

> "What Forex strategy should we test?"

Instead ask:

> "What combination of market states, participant incentives, information arrival, positioning, liquidity, volatility, and price response could create a temporary directional imbalance?"

Potential reasoning structure:

```text
KNOWN MARKET MECHANISM A
+
KNOWN MARKET MECHANISM B
+
OBSERVED FX BEHAVIOR C
+
CONTRADICTION / ANOMALY D
+
MATHEMATICAL REASONING
        ↓
NEW INTERPRETATION
        ↓
POSSIBLE MECHANISM
        ↓
OBSERVABLE FOOTPRINT
        ↓
FORMAL RESEARCH QUESTION
```

The resulting hypothesis should be independently formulated.

Do not claim that an idea is globally novel unless literature review supports that claim.

Use terms such as:

* independently synthesized;
* internally derived;
* newly formulated for this research program;
* independently constructed hypothesis.

---

# 6. DYNAMIC IDEA GENERATION

The research must remain dynamic.

Do NOT follow a rigid list such as:

```text
Test RSI
Test MACD
Test moving averages
Test breakout
Test mean reversion
...
```

That approach is explicitly discouraged.

Instead:

```text
CURRENT KNOWLEDGE
      ↓
CURRENT EVIDENCE
      ↓
STRONGEST UNANSWERED QUESTION
      ↓
NEW RESEARCH DIRECTION
```

If evidence reveals a surprising mechanism:

> investigate the mechanism.

If a family of ideas repeatedly fails:

> reduce research priority for that family.

If a null result contradicts an important assumption:

> investigate why.

If a promising result appears:

> stop broad exploration temporarily and understand it deeply before moving on.

Dynamic does not mean careless.

Formal validation must remain frozen and disciplined.

---

# 7. THE RESEARCHER'S CORE QUESTIONS

For every serious research direction ask:

### Why?

Why should this behavior exist?

### Why now?

Why should the effect occur at this particular time?

### Why here?

Why should it occur at this price or market state?

### Why this direction?

What creates the directional asymmetry?

### Who is acting?

Which participants or participant classes are likely responding?

### Who is disadvantaged?

Who may be:

* trapped;
* forced to adjust;
* late;
* hedging;
* unwinding;
* chasing;
* rebalancing;
* defending a level;
* or responding to changed information?

### What changed?

What is different after the event?

### What happens next?

What is the next logical consequence?

### What would falsify the mechanism?

Define this before formal validation.

---

# 8. FX-SPECIFIC MARKET THINKING

FX is fundamentally different from a single centralized futures order book.

The research must respect this.

FX is:

* decentralized;
* highly fragmented;
* globally traded;
* strongly time-zone dependent;
* heavily influenced by relative macroeconomic expectations;
* strongly affected by interest-rate differentials;
* sensitive to central-bank expectations;
* sensitive to scheduled economic releases;
* sensitive to risk sentiment;
* and characterized by changing liquidity across geographic sessions.

Therefore do not blindly import assumptions from centralized futures markets.

---

# 9. RELATIVE-VALUE THINKING

FX is inherently relational.

EUR/USD is not simply:

> "EUR strength."

It represents:

> **EUR strength relative to USD.**

Similarly:

* GBP/USD = GBP relative to USD
* USD/JPY = USD relative to JPY
* AUD/USD = AUD relative to USD
* USD/CAD = USD relative to CAD

Therefore research should frequently ask:

> What changed in the relative information set between the two currencies?

Examples of potentially relevant relationships:

```text
Currency A information
        +
Currency B information
        ↓
RELATIVE EXPECTATION
        ↓
FX RESPONSE
```

The strongest FX edges may come from **relative changes**, not absolute values.

---

# 10. CURRENCY-LEVEL THINKING

Where data permits, investigate whether individual currencies behave as latent common factors.

Conceptually:

```text
USD
EUR
GBP
JPY
AUD
CAD
CHF
NZD
```

Then ask:

> Is the movement of a currency pair being driven primarily by one currency factor, the other currency factor, or a change in their relative relationship?

This can potentially help distinguish:

* broad USD repricing;
* pair-specific behavior;
* cross-currency spillover;
* temporary dislocations;
* and relative-value opportunities.

Do not assume currency-factor models are useful.

Test them.

---

# 11. TIME-OF-DAY IS A FIRST-CLASS VARIABLE

FX is global and continuous across the week.

Therefore time-of-day should be treated as potentially fundamental to the mechanism.

Investigate objectively defined windows such as:

* Asia;
* London;
* London open;
* London/New York overlap;
* New York;
* late New York;
* session transitions;
* major market opens;
* major market closes.

But do not merely test:

> "Does EUR/USD go up at London open?"

Instead ask:

> What market-state transition occurs when liquidity and participants change?

For example:

```text
ASIA STATE
   ↓
EUROPEAN PARTICIPANTS ARRIVE
   ↓
LIQUIDITY CHANGES
   ↓
INFORMATION / POSITIONING IS REASSESSED
   ↓
PRICE RESPONSE
```

The mechanism must explain the behavior.

---

# 12. SESSION TRANSITIONS

Prioritize investigation of transitions such as:

```text
Asia → London
London → New York
New York → Late NY
```

Potential questions:

* Does prior-session positioning influence the next session?
* Does a move made in thin liquidity behave differently when deeper liquidity arrives?
* Does a prior-session extreme become more or less meaningful after a new participant group enters?
* Does the first response to a session transition contain information?
* Does a failed initial move predict a secondary move?

These are research questions, not assumptions.

---

# 13. MACROECONOMIC INFORMATION

FX is heavily influenced by information about:

* inflation;
* employment;
* GDP;
* central-bank policy;
* interest rates;
* monetary-policy expectations;
* economic growth;
* trade;
* government finances;
* risk sentiment;
* and geopolitical developments.

However:

> **Do not turn every macro release into a directional strategy.**

The interesting question is often:

> How does the market respond relative to what should have been expected?

---

# 14. EXPECTED VS OBSERVED MACRO RESPONSE

A powerful research framework is:

```text
EXPECTED INFORMATION
        ↓
EXPECTED MARKET RESPONSE
        ↓
ACTUAL INFORMATION
        ↓
ACTUAL MARKET RESPONSE
        ↓
COMPARE
        ↓
DEVIATION
        ↓
WHAT DOES THE DEVIATION MEAN?
```

For example:

```text
Strong economic surprise
        ↓
Expected currency appreciation
        ↓
Actual appreciation is weak
        ↓
Why?
        ↓
Potential information
```

Or:

```text
Moderate surprise
        ↓
Expected moderate response
        ↓
Actual response is extreme
        ↓
Why?
```

The **response conditional on expectations** may be more informative than the raw economic number.

---

# 15. EXPECTATION IS MORE IMPORTANT THAN THE RAW NUMBER

Where reliable expectation/consensus data exists, distinguish:

```text
ACTUAL
vs
EXPECTED
```

rather than only:

```text
ACTUAL
```

Potential constructs include:

* surprise;
* standardized surprise;
* surprise relative to historical distribution;
* surprise relative to market regime;
* surprise relative to recent expectations.

But avoid excessive feature engineering.

Every transformation needs an economic reason.

---

# 16. INFORMATION ARRIVAL

Research should explicitly model information arrival.

Potential categories include:

### Scheduled information

* central-bank decisions;
* inflation releases;
* employment reports;
* GDP;
* PMI;
* retail sales;
* major economic releases.

### Unscheduled information

* geopolitical shocks;
* emergency central-bank communication;
* unexpected political developments;
* sudden risk events.

The research must distinguish between:

```text
KNOWN INFORMATION
```

and:

```text
NEW INFORMATION
```

A market may behave differently when uncertainty is resolved than when information has been known for hours.

---

# 17. CENTRAL-BANK EXPECTATIONS

Do not only study:

> "Did the central bank raise rates?"

Investigate:

> "Did the market's expectation of the future policy path change?"

Potential concepts:

```text
POLICY EXPECTATION
        ↓
NEW INFORMATION
        ↓
EXPECTATION REVISION
        ↓
RATE DIFFERENTIAL EXPECTATION
        ↓
CURRENCY REPRICING
```

The research may investigate:

* policy surprises;
* guidance surprises;
* expectation changes;
* meeting types;
* communication changes;
* divergence between central banks;
* and persistence versus reversal after policy information.

Again, these are mechanism families, not predetermined strategies.

---

# 18. INTEREST-RATE DIFFERENTIAL THINKING

FX frequently reflects relative interest-rate expectations.

Therefore investigate concepts such as:

```text
RATE EXPECTATION A
        -
RATE EXPECTATION B
        =
RELATIVE POLICY EXPECTATION
        ↓
FX RESPONSE
```

Where appropriate, use market-implied rates or related instruments.

The objective is not simply:

> "Higher rates = stronger currency."

That is too simplistic.

The question is:

> Did the expected relative path of monetary policy change, and did the FX market price that change efficiently or with temporary asymmetry?

---

# 19. RISK-ON / RISK-OFF

Investigate whether currency behavior changes under different global risk states.

Potential observable context:

* equity-market movement;
* volatility;
* bond yields;
* commodity movement;
* broad USD behavior;
* credit conditions;
* cross-asset volatility.

But do not assume:

> risk-on → currency X.

Instead ask:

> Which relative currency relationships become more predictable under a specific risk transition?

---

# 20. COMMODITY-CURRENCY RELATIONSHIPS

For currencies such as:

* CAD;
* AUD;
* NZD;

investigate whether commodity and global-growth information changes their conditional FX behavior.

Potential mechanisms:

```text
COMMODITY SHOCK
        ↓
GLOBAL GROWTH / TERMS-OF-TRADE INTERPRETATION
        ↓
CURRENCY EXPECTATION
        ↓
FX RESPONSE
```

Do not assume the relationship is stable.

Test regime dependence.

---

# 21. CROSS-ASSET CONFIRMATION

Potentially relevant markets include:

* government bonds;
* yields;
* equity indices;
* volatility indices;
* commodities;
* credit;
* other FX pairs.

The key question is:

> Does another market reveal information about an FX state before the FX move occurs?

This distinction is essential.

A variable that moves simultaneously with FX may merely describe the same event.

A useful predictive variable should be observable **before the trade decision**.

---

# 22. LEAD-LAG RESEARCH

When studying another market, explicitly test:

```text
VARIABLE A at t
        ↓
FX at t + Δ
```

rather than:

```text
VARIABLE A
↔
FX
```

Investigate:

* lead;
* lag;
* persistence;
* reversal;
* event-conditioned lead;
* session-conditioned lead.

Do not assume causality from correlation.

---

# 23. PRICE AND VOLUME

Depending on the available FX dataset, investigate:

### Price

* returns;
* ranges;
* acceleration;
* deceleration;
* rejection;
* acceptance;
* breakouts;
* failed breakouts;
* reversals;
* momentum;
* compression;
* expansion.

### Tick volume / available volume measures

Treat volume carefully because spot FX does not have a single centralized exchange-wide volume feed.

Do not automatically interpret broker tick volume as centralized market volume.

If volume is used:

* document its source;
* understand its limitations;
* test whether it provides stable information;
* avoid overclaiming what it represents.

---

# 24. VOLATILITY

Volatility is potentially important but must not automatically be interpreted as directional.

Distinguish:

```text
DIRECTION
```

from:

```text
MAGNITUDE
```

A variable may reliably predict:

> "A large move is coming"

without predicting:

> "The move will be upward."

Therefore every candidate should explicitly identify whether it predicts:

* direction;
* magnitude;
* timing;
* or some combination.

---

# 25. VOLATILITY REGIMES

Investigate whether mechanisms behave differently during:

* low volatility;
* normal volatility;
* high volatility;
* volatility expansion;
* volatility contraction;
* post-event volatility;
* pre-event compression.

But only use regime conditioning when there is a mechanism.

Never create a volatility filter simply because it improves the backtest.

---

# 26. LIQUIDITY

Liquidity is central to FX.

Investigate whether behavior changes with:

* session transitions;
* holidays;
* major market closures;
* major announcements;
* unusually thin periods;
* overlapping sessions;
* extreme volatility.

Ask:

> Does the same price event mean something different under different liquidity conditions?

---

# 27. FAILED MOVES

A particularly important research family is:

```text
EVENT
 ↓
EXPECTED RESPONSE
 ↓
RESPONSE FAILS
 ↓
WHAT DOES THE FAILURE REVEAL?
```

Possible interpretations:

* exhaustion;
* absorption-like behavior;
* trapped participants;
* insufficient follow-through;
* opposing positioning;
* failed repricing;
* liquidity resistance;
* false breakout;
* temporary dislocation.

These are hypotheses.

They are not evidence until tested.

---

# 28. SECOND-ORDER EFFECTS

Do not stop at the first price response.

Ask:

```text
EVENT
 ↓
INITIAL MOVE
 ↓
PARTICIPANTS RESPOND TO INITIAL MOVE
 ↓
POSITIONING CHANGES
 ↓
SECONDARY MOVE
```

Sometimes the most valuable signal is not:

> "What happened immediately?"

but:

> "How did the market behave after the initial expected reaction?"

---

# 29. FAILURE OF EXPECTED RESPONSE

This should be treated as a major research concept.

Suppose:

```text
EVENT X
```

should historically create:

```text
MOVE Y
```

but instead:

```text
MOVE Y is unusually weak
```

Ask:

> What information is contained in the failure?

Potentially:

```text
EXPECTED PRESSURE
        ↓
WEAK ACTUAL RESPONSE
        ↓
OPPOSING PRESSURE
        ↓
NEW INFORMATION ABOUT POSITIONING
        ↓
POSSIBLE DIRECTIONAL ASYMMETRY
```

Test this carefully.

---

# 30. SEQUENCES

Prioritize coherent event sequences where justified.

Instead of:

```text
A → return
```

consider:

```text
A
 ↓
B
 ↓
C
 ↓
response/failure
 ↓
DIRECTION
```

Examples of conceptual sequences:

```text
large move
→
pause
→
failed continuation
→
reversal
```

or:

```text
session transition
→
break of prior extreme
→
failure to continue
→
return inside range
```

or:

```text
macro surprise
→
initial currency move
→
cross-asset confirmation/failure
→
secondary FX response
```

The sequence must represent a coherent mechanism.

Do not generate arbitrary combinations.

---

# 31. STATE TRANSITIONS

The central research model should increasingly become:

```text
STATE A
 ↓
EVENT
 ↓
STATE B
 ↓
OBSERVATION
 ↓
STATE C
 ↓
CONDITIONAL PROBABILITY
```

Ask:

> Does entering State B materially change the probability distribution of what happens next?

That is much more useful than simply asking whether a feature correlates with returns.

---

# 32. MARKET STATES

Potential states may involve:

* trend;
* range;
* compression;
* expansion;
* high volatility;
* low volatility;
* strong directional movement;
* weak directional movement;
* near structural level;
* away from structural level;
* pre-event;
* post-event;
* session transition;
* post-breakout;
* failed breakout;
* post-surprise;
* post-reversal.

These are conceptual states.

They must be objectively defined before formal testing.

---

# 33. STRUCTURAL LEVELS

Investigate objectively defined levels such as:

* prior-day high;
* prior-day low;
* previous close;
* session high;
* session low;
* overnight high/low where appropriate;
* weekly high/low;
* recent swing levels;
* event levels;
* volatility-derived boundaries;
* objectively calculated ranges.

Ask:

> Does an event have different meaning depending on where it occurs?

For example:

```text
EVENT
+
NEAR PRIOR EXTREME
+
OBSERVED RESPONSE
```

may contain more information than the event alone.

Do not assume this.

Test it.

---

# 34. LEVEL + EVENT + RESPONSE

A powerful conceptual framework is:

```text
STRUCTURAL CONTEXT
        +
EVENT
        +
OBSERVED RESPONSE
        ↓
CONDITIONAL OUTCOME
```

The response itself may be the most informative component.

For example:

```text
PRICE APPROACHES LEVEL
        ↓
BREAK
        ↓
DOES PRICE ACCEPT OR REJECT?
        ↓
CONDITIONAL DIRECTION
```

---

# 35. RELATIVE STRENGTH BETWEEN CURRENCIES

Because FX is relative, investigate whether information from multiple pairs can identify:

* broad USD strength;
* broad USD weakness;
* EUR-specific strength;
* GBP-specific strength;
* JPY-specific strength;
* AUD-specific strength;
* CAD-specific strength.

Potential conceptual representation:

```text
MULTIPLE FX PAIRS
       ↓
LATENT CURRENCY MOVEMENT
       ↓
RELATIVE MISPRICING
       ↓
POSSIBLE OPPORTUNITY
```

This should be treated as a research direction.

---

# 36. CROSS-PAIR DISAGREEMENT

Investigate situations where related FX pairs behave inconsistently.

Conceptually:

```text
CURRENCY A strengthens broadly
        ↓
PAIR X confirms
PAIR Y confirms
PAIR Z does NOT confirm
        ↓
DISAGREEMENT
        ↓
WHY?
```

Potential explanations:

* pair-specific information;
* liquidity;
* positioning;
* temporary dislocation;
* different sensitivity to risk;
* commodity exposure;
* rate expectations.

The disagreement may or may not contain predictive information.

Test it.

---

# 37. CURRENCY FACTOR DISLOCATIONS

Where enough data exists, investigate whether:

```text
EXPECTED CURRENCY FACTOR
        ↓
ACTUAL PAIR BEHAVIOR
        ↓
RESIDUAL / DEVIATION
```

may reveal temporary dislocations.

Potentially:

```text
COMMON USD MOVEMENT
+
PAIR-SPECIFIC RESIDUAL
```

could help identify situations where one pair temporarily behaves differently from its broader currency context.

Do not assume mean reversion.

The residual may contain information in either direction.

---

# 38. MACRO EVENT + PRICE RESPONSE

Do not simply classify:

> CPI day = trade.

Instead investigate:

```text
PRE-EVENT STATE
        ↓
EXPECTED CONSENSUS
        ↓
ACTUAL RELEASE
        ↓
SURPRISE
        ↓
INITIAL FX RESPONSE
        ↓
CROSS-ASSET RESPONSE
        ↓
FOLLOW-THROUGH / FAILURE
        ↓
SECONDARY DIRECTION
```

This sequence may contain substantially more information than the raw release.

---

# 39. PRE-EVENT COMPRESSION

Investigate whether markets behave differently when:

```text
EVENT RISK
+
VOLATILITY COMPRESSION
+
POSITIONAL UNCERTAINTY
```

are present before major information arrival.

Possible questions:

* Does compression predict magnitude only?
* Does it predict direction conditional on another event?
* Does the first post-event response reveal direction?
* Does an initial breakout fail disproportionately?
* Does the market overshoot and reverse?

Do not assume the answer.

---

# 40. POST-EVENT BEHAVIOR

The post-event period deserves separate research.

Potential windows:

* immediate reaction;
* first few minutes;
* first 15 minutes;
* first 30 minutes;
* first hour;
* later session.

Do not optimize the horizon first.

Ask:

> At what point does information become incorporated into price?

And:

> When does the initial reaction stop containing useful information?

---

# 41. INITIAL RESPONSE VS SECONDARY RESPONSE

A major research question:

```text
EVENT
 ↓
INITIAL RESPONSE
 ↓
SECOND RESPONSE
```

Possible outcomes:

```text
strong → continuation
strong → reversal
weak → continuation
weak → reversal
```

The research should determine whether one of these conditional states is systematically asymmetric.

---

# 42. EXPECTED VS OBSERVED PRICE RESPONSE

Construct research questions around:

```text
EXPECTED MOVE
vs
OBSERVED MOVE
```

For example:

```text
Large surprise
+
small price response
```

may mean something different from:

```text
Large surprise
+
large price response
```

Likewise:

```text
Small surprise
+
extreme price response
```

may reveal a different market state.

Do not assume which interpretation is correct.

---

# 43. MARKET RESPONSE AS INFORMATION

Treat price behavior itself as information.

A useful conceptual loop:

```text
NEW INFORMATION
      ↓
MARKET RESPONSE
      ↓
OBSERVE RESPONSE
      ↓
UPDATE BELIEF ABOUT MARKET STATE
      ↓
DECIDE WHAT IS MORE LIKELY NEXT
```

This is particularly important for intraday research.

The first move may not be the trade.

The **market's response to the first move** may be the information required to construct the trade.

---

# 44. PARTICIPANT INCENTIVES

For every serious mechanism, identify plausible participants.

Potential participant groups:

* commercial hedgers;
* asset managers;
* banks;
* macro funds;
* systematic funds;
* discretionary traders;
* corporates;
* central banks;
* liquidity providers;
* short-term traders.

Do not claim knowledge of their exact positioning unless data supports it.

Instead reason probabilistically.

Ask:

> What incentives would this participant have after the observed event?

---

# 45. THE NAMED-LOSER PRINCIPLE

A serious directional hypothesis should attempt to answer:

> Who is disadvantaged if price continues in the proposed direction?

Possible examples:

* traders who entered a failed breakout;
* participants positioned for continuation;
* hedgers facing changed currency exposure;
* traders caught on the wrong side of a repricing;
* participants who must rebalance after information changes.

The named loser is not proof.

It is a mechanism-building tool.

---

# 46. SMALL MOVES ARE VALID

Do not reject an edge because the expected movement is small.

A valid opportunity, at whatever timeframe the mechanism implies (Sec 2's own v1.9 reversal — intraday is illustrative here, not assumed), could be:

* 2 pips;
* 5 pips;
* 10 pips;
* 20 pips;
* or larger.

The correct question is:

> Is the favorable movement large enough relative to spread, commission, slippage, adverse excursion, and probability of capture?

A large average movement can still be useless if:

* entry is late;
* MAE is large;
* volatility is unstable;
* or costs consume the opportunity.

---

# 47. SCALP ECONOMICS

For every promising short-horizon mechanism measure:

```text
FAVORABLE MOVEMENT
+
PROBABILITY
+
TIME TO FAVORABLE MOVE
-
ADVERSE MOVEMENT
-
TRANSACTION COST
-
EXECUTION UNCERTAINTY
```

The relevant quantity is:

```text
E[P&L | QUALIFIED SETUP]
```

not:

```text
E[return | every bar]
```

---

# 48. MFE / MAE

For serious candidates calculate:

* MFE;
* MAE;
* time to MFE;
* time to MAE;
* target-before-stop probability;
* stop-before-target probability;
* excursion distributions;
* conditional excursion distributions.

The critical question:

> Does favorable movement tend to occur before meaningful adverse movement?

This determines whether the mechanism can actually be converted into a tradable setup.

---

# 49. ENTRY TIMING

Every candidate must answer:

1. What information creates the signal?
2. When does that information become available?
3. What is the earliest legitimate entry?
4. Is the entry at event completion or after confirmation?
5. Does the edge survive a small execution delay?
6. Does the edge disappear after the first favorable movement?
7. Is the entry realistically executable?

Never enter based on information that became available only after the move.

---

# 50. RESEARCH-DERIVED STOPS

Never choose stops arbitrarily.

Do not simply test:

* 5 pips;
* 10 pips;
* 15 pips;

and select the best historical result.

Instead derive the stop from:

* mechanism invalidation;
* structural levels;
* local volatility;
* excursion behavior;
* empirical MAE;
* event-specific behavior.

The stop should answer:

> **At what point is the mechanism that justified the trade no longer valid?**

---

# 51. EXIT ENGINEERING

Investigate exits based on mechanism.

Potential exits include:

* structural invalidation;
* target reached;
* time-based exit;
* reversal;
* loss of momentum;
* failure of confirmation;
* volatility-dependent exit;
* return to expected value;
* partial exit where justified.

Do not optimize exits independently from the mechanism.

---

# 52. EXECUTION COSTS

FX scalps are highly sensitive to costs.

Model where appropriate:

* bid/ask spread;
* commission;
* slippage;
* entry delay;
* exit delay;
* spread widening;
* event-time execution degradation;
* liquidity changes.

For small moves:

> **Execution assumptions can be the difference between an edge and no edge.**

Therefore gross profitability is insufficient.

---

# 53. NET EXPECTANCY

The final economics should resemble:

```text
GROSS EXPECTANCY
-
SPREAD
-
COMMISSION
-
SLIPPAGE
-
EXECUTION EFFECT
-
OTHER REALISTIC COSTS
=
NET EXPECTANCY
```

A candidate that only works before costs is not a successful strategy.

---

# 54. DATA QUALITY

Before trusting any result verify:

* timestamps;
* timezone;
* daylight-saving transitions;
* session definitions;
* weekend handling;
* Sunday/Monday boundaries;
* broker/data-source differences;
* bid/ask availability;
* mid-price construction;
* missing observations;
* duplicated observations;
* economic-event timestamps;
* revised economic data;
* publication-time accuracy;
* historical symbol conventions.

FX-specific timestamp errors can create false edges.

---

# 55. BID / ASK AND MID-PRICE DISCIPLINE

Where bid and ask data are available:

Do not backtest all entries/exits using mid-price and then claim realistic execution.

Model:

```text
LONG ENTRY  → ASK
LONG EXIT   → BID

SHORT ENTRY → BID
SHORT EXIT  → ASK
```

or use another explicitly justified execution model.

If only mid-price is available:

* document the limitation;
* estimate costs conservatively;
* do not pretend execution is exact.

---

# 56. NEWS TIMESTAMP INTEGRITY

Economic-event research requires especially strict timestamp discipline.

Verify:

* scheduled release time;
* actual publication time;
* timezone;
* daylight-saving adjustments;
* whether revisions were known at the historical timestamp;
* whether consensus data was genuinely available before release.

Never use revised information that was unavailable at the time.

---

# 57. LOOKAHEAD CONTROL

Every feature must answer:

> Was this information known at the exact moment of entry?

Examples of potential leakage:

* daily high/low calculated using the full day;
* future session information;
* revised macroeconomic data;
* final economic values not known at release;
* future volatility;
* future spread;
* future range;
* future close;
* future positioning.

If leakage is discovered:

1. stop;
2. document;
3. correct;
4. rerun;
5. distinguish original and corrected results.

---

# 58. DISCOVERY VS VALIDATION

### Discovery

May be dynamic.

Allowed:

* exploratory analysis;
* visualization;
* hypothesis generation;
* descriptive statistics;
* feature investigation;
* conditional analysis;
* sequence exploration;
* mechanism comparison.

### Validation

Must be:

* frozen;
* pre-specified;
* reproducible;
* untouched.

Never change a hypothesis after seeing validation results and then call the modified version validated.

---

# 59. MULTIPLE TESTING

Track the search process.

Do not:

```text
TEST 500 VARIANTS
        ↓
PICK BEST
        ↓
DECLARE DISCOVERY
```

Instead:

```text
EXPLORATION
        ↓
FORMAL HYPOTHESIS
        ↓
FREEZE
        ↓
VALIDATE
```

Maintain a research ledger containing:

* hypothesis ID;
* date;
* mechanism;
* variables;
* rationale;
* formalization;
* result;
* disposition.

---

# 60. INDEPENDENT BETS

Do not treat every minute as an independent observation.

Overlapping observations can dramatically inflate significance.

Define:

* independent event;
* entry;
* holding period;
* non-overlapping trade;
* clustering;
* dependence structure.

Statistical significance must reflect actual independent information.

---

# 61. STATISTICAL DISCIPLINE

Report where appropriate:

* sample size;
* independent events;
* mean;
* median;
* hit rate;
* effect size;
* confidence interval;
* statistical test;
* p-value;
* development;
* validation;
* replication;
* robustness;
* MFE;
* MAE;
* expectancy;
* net expectancy.

Never allow:

> "p < 0.05"

to become synonymous with:

> "tradable."

---

# 62. MULTIPLE HORIZONS

When a mechanism is discovered, do not automatically choose the horizon with the strongest result.

Investigate nearby horizons.

For example:

```text
1 min
5 min
10 min
15 min
30 min
60 min
```

or other mechanism-appropriate horizons.

The goal is to understand the temporal shape of the effect.

---

# 63. TEMPORAL DECAY

Ask:

> How quickly does the information decay?

Conceptually:

```text
SIGNAL
 ↓
IMMEDIATE EFFECT
 ↓
WEAKER EFFECT
 ↓
NO EFFECT
```

This is extremely important for scalp design.

A strong 5-minute effect may be useless if the signal becomes known only after minute 4.

---

# 64. ROBUSTNESS

For promising candidates test reasonable perturbations:

* nearby thresholds;
* nearby event windows;
* nearby horizons;
* nearby entry delays;
* nearby stop geometry;
* nearby targets;
* different sessions;
* different volatility regimes;
* different years;
* different market conditions.

Robustness should ideally be planned before inspecting results.

---

# 65. REGIME ROBUSTNESS

Investigate whether the mechanism survives:

* low-volatility periods;
* high-volatility periods;
* inflationary periods;
* tightening cycles;
* easing cycles;
* crisis periods;
* calm periods;
* different liquidity environments;
* different calendar periods.

Do not assume a historical relationship is permanent.

---

# 66. WALK-FORWARD LOGIC

Whenever enough data exists, prefer chronological evaluation.

Conceptually:

```text
DEVELOPMENT
   ↓
FREEZE
   ↓
VALIDATION
   ↓
NEW PERIOD
   ↓
REPLICATION
```

Do not repeatedly refit until the future period becomes favorable.

---

# 67. OUT-OF-SAMPLE EVIDENCE

A candidate is not established because development works.

Require independent evidence.

The central question is:

> Does the relationship continue in data that was not used to formulate the hypothesis?

---

# 68. REPLICATION

A strong candidate should ideally replicate:

* across time;
* across related currency pairs where mechanism predicts it;
* across sessions where appropriate;
* under nearby parameter values;
* and under realistic execution assumptions.

Failure to replicate must be taken seriously.

---

# 69. PSR / DSR / PBO / CPCV

Where appropriate use:

* Probabilistic Sharpe Ratio;
* Deflated Sharpe Ratio;
* Probability of Backtest Overfitting;
* Combinatorial Purged Cross-Validation;
* purging;
* embargoing;
* bootstrap methods;
* permutation tests.

Do not blindly apply sophisticated methods.

Use each method only when appropriate to the structure of the research.

---

# 70. PLACEBOS AND NEGATIVE CONTROLS

Where appropriate construct falsification tests.

Examples:

* shifted event times;
* unrelated event times;
* placebo dates;
* randomized labels;
* opposite conditioning;
* unrelated currency pairs;
* pre-event windows where the information should not yet exist.

A real mechanism should behave differently from an appropriate placebo.

---

# 71. NULL RESULTS

A null result is valuable.

It may indicate:

* the mechanism is false;
* the effect is too small;
* the representation is wrong;
* the timing is wrong;
* the effect is conditional;
* the effect is unstable;
* or the data cannot measure it.

Do not automatically rescue a null.

Do not repeatedly modify a null until something becomes significant.

---

# 72. ARTIFACT DETECTION

Be suspicious of:

* one-year concentration;
* one-month concentration;
* one event driving the result;
* one currency pair driving the result;
* one threshold;
* one session;
* one volatility regime;
* one unusual crisis period;
* timestamp errors;
* leakage;
* overlapping events;
* unrealistic execution;
* spread assumptions;
* selection bias.

If removing one small subset destroys the entire result, investigate why.

---

# 73. MACHINE LEARNING

ML is permitted primarily as a discovery assistant.

Preferred process:

```text
MARKET UNDERSTANDING
        ↓
REASONED VARIABLES
        ↓
ML EXPLORATION
        ↓
RELATIONSHIP DISCOVERY
        ↓
HUMAN INTERPRETATION
        ↓
MECHANISM
        ↓
FROZEN HYPOTHESIS
        ↓
FORMAL VALIDATION
```

Do not do:

```text
MODEL
 ↓
HIGH BACKTEST RETURN
 ↓
DEPLOY
```

An opaque model is not sufficient.

Where ML discovers a relationship, attempt to reduce it to an interpretable mechanism.

---

# 74. MATHEMATICAL DISCOVERY

Mathematics should be used not only for testing but for discovering useful representations.

Potential tools:

* conditional probability;
* Bayes reasoning;
* expected value;
* distributions;
* transition probabilities;
* hazard functions;
* survival analysis;
* normalized returns;
* volatility scaling;
* residual analysis;
* relative-value measures;
* ratios;
* differences;
* standardized surprises;
* conditional distributions;
* excursion analysis.

Do not mechanically generate thousands of transformations.

The question is:

> Does the mathematical representation correspond to a meaningful market mechanism?

---

# 75. NONLINEARITY

Do not assume relationships are linear.

Investigate where justified:

* thresholds;
* asymmetric responses;
* nonlinear state transitions;
* saturation;
* regime interactions;
* conditional effects;
* tail behavior.

But complexity must have a reason.

---

# 76. DIRECTION VS MAGNITUDE

Every research result must be classified.

### Directional

Predicts:

> UP vs DOWN.

### Magnitude

Predicts:

> LARGE vs SMALL movement.

### Timing

Predicts:

> WHEN movement is more likely.

### Combined

Predicts multiple dimensions.

Never present a magnitude predictor as a directional edge.

---

# 77. THE SCALP VIABILITY GATE

Before promoting a mechanism, evaluate:

1. directional probability;
2. MFE;
3. MAE;
4. target-before-stop probability;
5. time to target;
6. time to stop;
7. entry timing;
8. stop geometry;
9. execution uncertainty;
10. spread;
11. commission;
12. slippage;
13. gross expectancy;
14. net expectancy;
15. validation;
16. replication.

The central question:

> **Can this mechanism produce enough favorable movement before enough adverse movement to create positive net expectancy?**

---

# 78. DO NOT USE RISK MANAGEMENT TO CREATE AN EDGE

The order is:

```text
MECHANISM
 ↓
SIGNAL
 ↓
EVIDENCE
 ↓
VALIDATION
 ↓
ENTRY ENGINEERING
 ↓
STOP ENGINEERING
 ↓
EXIT ENGINEERING
```

Do not take a weak directional signal and rescue it with elaborate stops.

Risk management should improve implementation.

It should not manufacture profitability.

---

# 79. EDGE VS SIGNAL VS STRATEGY

Keep these separate.

### EDGE / MECHANISM

Why should the market temporarily become asymmetric?

### SIGNAL

How do we recognize the state?

### ENTRY

When do we enter?

### RISK

Where is the mechanism invalidated?

### EXIT

When do we leave?

### STRATEGY

The complete executable system.

Do not confuse these layers.

---

# 80. POTENTIAL MECHANISM FAMILIES

These are **research directions only**.

Do not treat them as predefined strategies.

Potential families include:

### 80.1 Failed continuation

```text
Directional event
 ↓
Expected continuation
 ↓
Continuation weakens
 ↓
Potentially trapped participants
 ↓
Secondary move
```

### 80.2 Breakout acceptance/rejection

```text
Structural level
 ↓
Break
 ↓
Observe response
 ↓
Acceptance OR rejection
 ↓
Conditional direction
```

### 80.3 Macro surprise asymmetry

```text
Expected value
 ↓
Actual release
 ↓
Surprise
 ↓
Initial response
 ↓
Follow-through OR failure
 ↓
Secondary response
```

### 80.4 Cross-asset disagreement

```text
Related market moves
 ↓
FX fails to confirm
 ↓
Disagreement
 ↓
Information
 ↓
Potential adjustment
```

### 80.5 Currency-factor disagreement

```text
Broad currency strength
 ↓
Individual pair disagrees
 ↓
Residual
 ↓
Investigate
```

### 80.6 Session transition

```text
Old participant regime
 ↓
New participant regime
 ↓
Liquidity changes
 ↓
Positioning changes
 ↓
Price response
```

### 80.7 Compression → expansion

```text
Compression
 ↓
Catalyst
 ↓
Expansion
 ↓
Direction?
```

### 80.8 Expansion → exhaustion

```text
Large move
 ↓
Follow-through
 ↓
Weakening response
 ↓
Possible reversal
```

### 80.9 Expected-vs-observed response

```text
Expected response
 ↓
Actual response
 ↓
Deviation
 ↓
Interpretation
```

### 80.10 Post-event second-order response

```text
Event
 ↓
Initial reaction
 ↓
Market reassesses
 ↓
Second reaction
```

These are starting conceptual families, not strategies to copy.

---

# 81. SEARCH FOR NEW MECHANISMS BEYOND THIS LIST

The mechanism families above are not the boundaries of the research.

If evidence suggests a better question:

> pursue the better question.

If a completely new mechanism appears:

> investigate it.

Do not continue testing old categories simply because they are listed here.

The research should always ask:

> **What is the most promising unanswered question right now?**

---

# 82. PRIORITIZATION

When selecting the next research direction, score conceptually on:

1. strength of mechanism;
2. directional plausibility;
3. observable representation;
4. data quality;
5. natural timing;
6. clarity of the realistic execution profile the mechanism implies (whatever timeframe that turns out to be — Sec 2's own v1.9 reversal, no longer scored for being specifically intraday);
7. potential small-stop geometry;
8. potential economic value;
9. falsifiability;
10. independence from previously tested ideas.

Do not simply choose the idea with the highest expected backtest return.

---

# 83. AVOID REDUNDANT RESEARCH

If ten tests have already demonstrated that a particular family does not work, do not continue spending the majority of research budget there without a genuinely new reason.

The research ledger should maintain:

```text
TESTED
SUPPORTED
NULL
REJECTED
BLOCKED
ARTIFACT
```

and use this information to guide future exploration.

---

# 84. KNOWLEDGE MEMORY

Maintain a living research memory containing:

### A. Established knowledge

What we have strong evidence for.

### B. Failed ideas

What has already been tested and rejected.

### C. Open questions

What remains unknown.

### D. Mechanisms under investigation

Current promising research directions.

### E. New insights

Unexpected observations that may lead to future mechanisms.

### F. Candidate strategies

Only genuinely advanced candidates.

The purpose is to avoid repeating research and to let new ideas build upon previous understanding.

---

# 85. RESEARCH LEDGER

Every formal experiment should record:

* hypothesis ID;
* date;
* pair;
* market universe;
* dataset;
* date range;
* timeframe;
* event definition;
* state definition;
* direction;
* horizon;
* entry;
* stop;
* exit;
* cost assumptions;
* independent-bet definition;
* sample size;
* mean;
* median;
* hit rate;
* effect size;
* statistical test;
* p-value;
* confidence interval;
* development;
* validation;
* replication;
* robustness;
* MFE;
* MAE;
* time to MFE;
* time to MAE;
* expectancy;
* net expectancy;
* mechanism;
* named loser;
* limitations;
* classification.

---

# 86. FORMAL HYPOTHESIS REQUIREMENTS

Before a mechanism becomes a formal hypothesis, it must have:

### Mechanism

Why should the behavior exist?

### Observable representation

How can the mechanism be measured?

### Direction

What directional outcome is predicted?

### Timing

When does the signal become available?

### Conditioning

Under what market state should it operate?

### Falsification

What result would disprove it?

### Economic logic

Why could the movement be large enough to trade?

### Execution logic

Can the opportunity actually be entered and exited?

Only then freeze it.

---

# 87. HYPOTHESIS FREEZING

Once promoted to formal testing, record:

```text
HYPOTHESIS
DIRECTION
PAIR
EVENT
STATE
ENTRY
STOP
EXIT
HORIZON
COST MODEL
STATISTICAL TEST
VALIDATION DESIGN
```

Do not change these because development results are disappointing.

Changes create a new hypothesis.

---

# 88. DEVELOPMENT

Development is where the hypothesis is initially evaluated.

Use it to determine:

* whether the predicted effect exists;
* approximate magnitude;
* temporal behavior;
* MFE/MAE;
* plausible execution;
* robustness.

Do not repeatedly tune until the development block looks perfect.

---

# 89. VALIDATION

Validation must be untouched.

The validation period must not influence:

* thresholds;
* event definitions;
* stop selection;
* target selection;
* pair selection;
* time windows;
* filters.

If validation is used to modify the strategy, that modified version requires another independent validation period.

---

# 90. REPLICATION

Replication asks:

> Does the mechanism continue to exist after the original discovery period?

A replicated effect is much more valuable than a highly optimized development result.

---

# 91. ECONOMIC SIGNIFICANCE

Statistical significance is not enough.

Evaluate:

```text
STATISTICAL SIGNIFICANCE
+
ECONOMIC SIGNIFICANCE
+
EXECUTABILITY
+
ROBUSTNESS
```

A tiny p-value with:

* 1 pip gross edge;
* 1.5 pip spread;
* substantial slippage;

is not a strategy.

---

# 92. EDGE DECAY

Ask:

> Is the edge becoming weaker over time?

Potential reasons:

* market adaptation;
* structural changes;
* liquidity changes;
* technology;
* regulation;
* macro regime changes;
* data-source changes.

A strategy must be monitored after discovery.

---

# 93. PAIR TRANSFER

When a mechanism theoretically relates to several currency pairs, test whether it transfers.

For example:

```text
USD mechanism
 ↓
EUR/USD
GBP/USD
AUD/USD
USD/JPY
USD/CAD
...
```

A mechanism that appears only in one pair may be:

* genuinely pair-specific;
* data-specific;
* regime-specific;
* or an artifact.

Do not assume transferability.

---

# 94. SESSION TRANSFER

Likewise ask:

> Does the mechanism exist across different FX sessions?

If it works only during a particular session, explain why.

A session restriction is acceptable if the mechanism explains it.

---

# 95. COST STRESS TEST

For serious candidates test realistic cost ranges.

For example:

```text
BASE COST
+
MODERATELY WORSE COST
+
STRESSED COST
```

If profitability disappears under tiny increases in spread/slippage, the candidate should be considered fragile.

---

# 96. ENTRY DELAY STRESS TEST

Test:

```text
SIGNAL
→ immediate entry
→ +small delay
→ +larger delay
```

A genuine usable edge should have a defensible relationship between signal timing and execution.

If the entire edge exists for one exact historical timestamp, treat it skeptically.

---

# 97. SMALL PARAMETER PERTURBATION

If a threshold is 1.0, investigate nearby values such as:

```text
0.9
1.0
1.1
```

or an equivalent mechanism-appropriate neighborhood.

The objective is not to optimize.

It is to determine whether the phenomenon exists as a region rather than a single magic number.

---

# 98. VISUAL INSPECTION

For promising mechanisms, inspect examples visually.

Look at:

* winning examples;
* losing examples;
* edge cases;
* different regimes;
* failed signals;
* extreme events.

Ask:

> Does the chart behavior resemble the proposed mechanism?

Visual inspection is not validation.

It is a mechanism-understanding tool.

---

# 99. SURPRISING RESULTS

If an experiment produces an unexpected result:

STOP.

Do not immediately move on.

Ask:

1. Is the result real?
2. Is the data correct?
3. Is there leakage?
4. Is the relationship economically plausible?
5. What mechanism could explain it?
6. Is it conditional?
7. Is it stable?
8. Is it genuinely new?
9. What new experiment should follow?

A surprising result may be more valuable than a predictable result.

---

# 100. NEGATIVE SURPRISES

A failed hypothesis may reveal a more important mechanism.

For example:

```text
EXPECTED:
event → continuation

OBSERVED:
event → weak continuation

NEXT QUESTION:
why?
```

Do not automatically classify the original idea as simply "bad."

Investigate whether the failure itself contains information.

---

# 101. DO NOT FORCE DIRECTION

FX contains many strong predictors of:

* volatility;
* magnitude;
* liquidity;
* event risk.

These do not automatically create directional edges.

If a variable predicts magnitude but not direction:

> record it honestly as a magnitude finding.

Do not manufacture direction.

---

# 102. DO NOT FORCE A TRADE

The program does not need to produce a strategy from every research family.

The correct outcome may be:

```text
NO EDGE
```

That is a successful research result.

---

# 103. SELECTIVITY

The final strategy does not need to trade every day.

A setup can be highly selective.

Preferred:

```text
RARE
+
STRONG
+
REPEATABLE
+
EXECUTABLE
```

over:

```text
FREQUENT
+
WEAK
```

---

# 104. STRATEGY QUALITY HIERARCHY

Prefer:

### Tier 1

Mechanism + directional asymmetry + strong validation + realistic economics.

### Tier 2

Strong mechanism + promising evidence + incomplete validation.

### Tier 3

Interesting statistical result but uncertain mechanism/economics.

### Tier 4

Exploratory observation.

Do not deploy Tier 3 or Tier 4.

---

# 105. CLASSIFICATIONS

Use exactly:

* **SUPPORTED**
* **PROMISING/EXPLORATORY**
* **MARGINAL**
* **NULL**
* **REJECTED**
* **REJECTED FOR ECONOMICS** (added v1.3, Sec 0.5.9 — a genuine, causally-clean, statistically real effect for which no plausible mechanism can be identified after deliberate effort; distinct from plain REJECTED, which is reserved for evidence that actively contradicts its own proposed mechanism/direction)
* **BLOCKED**
* **ARTIFACT**

Do not upgrade a classification because a result is exciting.

---

# 106. COMMUNICATION STANDARD

Every major claim made in this research program must be identified as exactly one of the following five kinds. State which kind a claim is; do not leave it ambiguous.

### 1. Established fact

Something independently verifiable and not in dispute — a data value actually observed, a rule of a data source or venue, a mathematical identity, a directly-quoted published number.

### 2. Statistical evidence

A result produced by this program's own research on this program's own data, stated together with its sample size, statistical test, significance, and development/validation/replication status. A statistical-evidence claim is only as strong as the discipline (§58–§72) that produced it, and must say so.

### 3. Engineering judgment

A design choice made using professional experience where no single correct answer exists — a cost assumption, a window length, a default parameter, a data-source choice. Label it as judgment, not as evidence, and state the reasoning behind it.

### 4. Reasonable hypothesis

A mechanism-grounded, falsifiable idea that has not yet been tested against data, or that was tested only in a preliminary/underpowered way. A finding from outside this program (a book, a market commentary, another research program) is at most a reasonable hypothesis here — never restated as if it were this program's own evidence.

### 5. Speculation

Weaker than a reasonable hypothesis — a plausible-sounding idea without a clearly stated mechanism or falsification path yet. Used sparingly, always flagged as speculation.

If confidence in a claim is low, say so explicitly. If the evidence available is insufficient to answer a question, say that plainly, and either perform the research needed to answer it or state clearly that it remains open — never answer past the evidence with the uncertainty left unstated.

---

# 107. SESSION-START PROTOCOL

At the start of any research session on this program:

1. Re-read this document in full. It is the source of truth for method; a remembered summary of it is not sufficient.
2. Review the research ledger (§85, §109) and the knowledge-memory record (§84) in enough depth to state concretely what has already been tested, what is currently classified how, and what the strongest open question is.
3. Re-verify current data coverage for every pair in active use — do not trust a remembered coverage date; confirm it directly (§108).
4. Re-verify the current state of any per-pair variant budget (§109) from the ledger itself, not from memory.
5. Identify the next highest-priority research direction and state why, following §6's own dynamic-prioritization discipline — prefer a genuinely promising open thread over restarting a broad, already-sampled search merely because it is next on a list.
6. Proceed with Discovery-phase work freely; treat any change to a frozen, formally-validated hypothesis (§87–§89) as requiring the same freeze discipline it always has, session boundary or not.
7. If something genuinely required to continue is missing — data access, a credential, a clarification only the owner can give — say so plainly and record it as an open item (§84.C) rather than working around it silently or stalling indefinitely on it.

---

# 108. DATA SOURCES AND INSTRUMENT UNIVERSE

This section is deliberately concrete, unlike the conceptual sections above, because research cannot begin without an actual, named data source.

**Primary intraday price data**: Dukascopy's own free historical tick/1-minute data feed (`https://datafeed.dukascopy.com`), the same vendor and access method already used and verified working elsewhere on this machine (a sibling project's own `xauusd-dukascopy-downloader/` tool). Dukascopy publishes genuine bid and ask series (not a single mid-only feed), directly satisfying §55's own bid/ask discipline, and covers all seven initial-priority pairs (§1) back many years. This is an **engineering judgment** (§106.3): chosen for being free, already proven accessible from this environment, and bid/ask-complete — not because it is the only possible or the objectively best FX data vendor. If a better-suited source becomes available later, switching is a data-infrastructure decision, not a change to any already-frozen hypothesis.

**Volume**: Dukascopy's own tick-count-derived volume is broker-specific, not a centralized FX tape (§23 already requires this caveat) — any use of it must be labeled as broker-specific and never treated as a market-wide figure.

**Macroeconomic and rate data**: sourced opportunistically from whatever free, verifiable feed is available and appropriate to the specific question (e.g., a central bank's own published calendar and decisions, a statistics agency's own release calendar, FRED-style series for relative rate context) — each source cited and dated at first use, per §106's own established-fact standard, not assumed reliable indefinitely.

**Sample-period convention**: absent a mechanism-specific reason to do otherwise, use a chronological development/validation split with the validation block being the most recent, genuinely untouched portion of available history — mirroring §66's own walk-forward logic. The exact boundary is chosen per-hypothesis and stated in the pre-registration record (§85), not fixed globally in advance, since different pairs and mechanisms may have different genuinely relevant sample lengths.

**Coverage must be verified fresh, not assumed**, per §107's own session-start protocol — a data pull's own end date recorded in an early research note will go stale.

**Non-OHLC data sources now in active use (v1.3, Sec 0.5) — honest inventory as of 2026-09-13, verified by direct directory listing, not assumed.** This project's own `data/` directory holds, in addition to the Dukascopy corpus above: `data/econ_calendar/cpi_release_dates.csv` (184 rows, 2008–present) and `data/econ_calendar/nfp_release_dates.csv` (250 rows, 2004–present) — scheduled US release dates only, no surprise/consensus values. **A second, much larger reusable corpus exists on this same machine** in the sibling MNQ/XAU-USD program's own `C:\Users\USER\Desktop\MNQ-Futures-trading\data\` directory, already downloaded and cleaned there for its own (different) research — reusing it here is an engineering judgment (Sec 106.3: free, already-verified, already on disk, no new download needed), never treated as evidence for this program until independently tested on FX data. Reused **read-only**; nothing in the sibling project is modified. Confirmed present and relevant to FX: `cftc_cot/eurusd_tff_weekly.csv`, `gbpusd_tff_weekly.csv`, `usdjpy_tff_weekly.csv` (weekly Traders-in-Financial-Futures leveraged-fund and asset-manager net positioning, back to 2010 — CFTC's own real publish lag, Tuesday's-own-data-published-the-following-Friday, must be applied per Sec 0.5.6, not the report's own "as-of" date); `dxy/dxy_daily_full_history.csv` (ICE Dollar Index daily close, 2007–2026-08); `external_macro/fred_dgs10.csv`, `fred_dgs2.csv`, `fred_dfii10.csv` (US nominal 10Y/2Y and 10Y TIPS-implied real yield, daily, FRED, back to 2003 for DFII10) — genuinely available is only the **USD side** of any rate-differential story (no Euro-area Bund, UK Gilt, or JPY JGB yield series are present in either project as of this writing; a genuine EUR-USD or GBP-USD rate-DIFFERENTIAL test needs the foreign leg identified and sourced separately, or the USD-only leg used as an explicitly-labeled partial proxy for "USD funding-cost direction," never silently presented as a genuine differential); `external_macro/fred_vixcls.csv`, `fred_vxvcls.csv`, `fred_gvzcls.csv` (VIX, 3-month VIX, gold-vol, general risk-appetite proxies); `external_macro/fred_bamlh0a0hym2.csv` (high-yield credit spread, blocked to ~2023-08 onward on FRED's own copy per `reference_ice_bofa_fred_blocked.md`); `external_macro/fomc_meeting_dates.csv`, `cpi_release_dates.csv`, `nfp_release_dates.csv` (identical to this project's own econ_calendar, confirms no discrepancy); `external_macro/epu_monthly.csv` (Economic Policy Uncertainty index); `intl_indices/gdaxi_daily_2020_2023.csv`, `n225_daily_2020_2023.csv` (DAX, Nikkei — cross-asset/cross-region equity context, narrow 2020-2023 coverage only). **What is genuinely missing, not fabricated as a workaround**: no Eurozone or UK sovereign-yield series (blocks a true EUR/USD or GBP/USD rate-differential construction); no CME FX futures volume/open-interest series distinct from the spot corpus; no FX options-implied-volatility surface; no order-book/depth data for any FX pair (spot FX has no consolidated book to begin with, Sec 8); no tick-level FX trade data beyond Dukascopy's own 1-minute bid/ask. Any future construction using one of these confirmed-present sources must state which one, its own coverage window, and its own causal-availability determination (Sec 0.5.6) in the ledger entry itself — never assumed clean by analogy to a similar-looking series.

---

# 109. VARIANT BUDGET, RESEARCH LEDGER FORMAT, AND REOPENING POLICY

**Variant budget**: each currency pair in active scope (§1) carries its own independent formal-trial budget, entirely separate from every other pair's — a formal, pre-registered, Gate-1/Gate-2 test on EUR/USD never draws against GBP/USD's own budget, and vice versa. Only a formal, frozen, pre-registered hypothesis test (§86–§89) consumes budget; Discovery-phase exploration (§58) of any kind, on any pair, is always budget-free. No specific numeric budget is fixed in this document in advance of any actual research — the first formal trial on a given pair should propose and record a reasonable per-pair ceiling (an engineering judgment, §106.3, stated explicitly) rather than inheriting a number from an unrelated program.

**Reopening policy**: a hypothesis once classified NULL, REJECTED, BLOCKED, or ARTIFACT (§105) stays closed by default. Reopening it requires a documented, specific justification — a genuine data or timeframe mismatch in the original test, an implementation error found on review, new external evidence, or a genuinely refined mechanism (usually better registered as a new, related hypothesis than as a literal reopening). Starting research on a new pair, or under a broadened data scope, is never itself a reopening of a different pair's or a different scope's own closed work.

**Ledger format**: every formal experiment is recorded with the full field set already specified in §85. Every Discovery-phase screen that reaches a real conclusion (even NULL) should also be recorded, at minimum: hypothesis sketch, pair(s), date range, construction, result, and classification — so that §83's own "avoid redundant research" discipline and §84's own knowledge-memory record are actually usable by a future session, not merely aspirational.

---

# 110. ENGINEERING STANDARDS

The research code is the production code — write it to the same standard either way. Prefer reusing already-built, already-verified infrastructure (a data loader, a significance-testing utility, a session-labeling function) over rewriting it, but never port a pair-specific or venue-specific assumption into a context it does not actually apply to (e.g., a JPY pip-size convention applied to a non-JPY pair). Document a major design or data-source change when it happens, in this file's own revision log (§111), including what changed and why. Verify any new analytical function against a known boundary case before trusting its output on real data — this has caught real, otherwise-silent bugs in comparable programs and should be treated as a standing habit, not an occasional nicety.

---

# 111. LIVING DOCUMENT AND REVISION LOG

This document, like the research it governs, may be revised whenever evidence or experience justifies it — a rule that turns out to be unclear, a gap that turns out to matter, a section that turns out to be unused, are all fair to revise. Do not preserve a section purely because it is already written. Every substantive revision to this document (not a Discovery-phase research result — those go in the ledger, §109) is recorded below, newest at the bottom, with a version number, a date, and a one-line reason.

## Revision Log

| Version | Date | Change |
|---|---|---|
| 1.0 | 2026-09-06 | Owner-authored framework (§0–105) received across two identically-truncated pastes, cut off mid-§106. Saved as the founding document of a new, separate project (`FX-Majors-trading`), deliberately kept independent from the sibling MNQ/XAU-USD futures research program. |
| 1.1 | 2026-09-06 | Owner directed full completion of the document (owner would be unavailable to supply the missing tail) and immediate start of research work. §106 completed (the five-part communication standard, matching the pattern already established by the visible fragment); §107–§111 added to supply the operational scaffolding §84–§85 already presuppose but never concretized (session-start protocol, a named data source, variant-budget/reopening policy, engineering standards, this revision log) — none of these additions alter or contradict §0–105, which remain exactly as received. |
| 1.2 | 2026-09-12 | **Program RESUMED, owner-directed, after its own explicit prior "never come back to FX, ever... go back to MNQ and goldusd" pause given later the same day this program was founded (2026-09-06) — the owner's own request today ("can we change the research to forex... lets change and dig and dig and hunt and never give up") is the fresh, explicit override that pause itself required before any resumption (a standing discipline already established on the sibling MNQ/XAU-USD program for exactly this situation).** No prior research finding in this document or `reports/RESEARCH_LEDGER.md` is altered, reopened, or discarded by this resumption — all 8 already-tested hypotheses (FX_H1–FX_H8, see the ledger) stand exactly as previously classified. **§2 (INTRADAY REQUIREMENT) updated**: discovery may now use any timeframe including daily/weekly for higher-timeframe context; final execution/holding period may extend up to 4 hours (relaxed from a strict same-calendar-day close), full detail inline in §2 above. Sibling program's own MNQ/XAU-USD autonomous Track B hunt is correspondingly paused (not closed) per the owner's own redirect — `MNQ_CAA1`/`MNQ_SMBR1`/`MNQ_MDEHV1` remain frozen there, untouched. Header version number also corrected to match this log (was stuck at 1.0 despite the 1.1 entry above already being in force). Framework-only revision — no hypothesis tested, no result altered, no variant budget consumed (no pair has ever had a formal per-pair budget declared, per §109 — the first formal trial on any pair still proposes its own ceiling when the time comes). |
| 1.3 | 2026-09-13 | **Owner-directed philosophy shift, given after reviewing the FX_H1-FX_H26 record (23+ screens, real volatility/range-persistence structure but almost no robust directional information): "be dynamic... FX is NOT restricted to OHLC-only data... use news posts, journeys posts or releases... go to primary sources of data... do for all major fx pairs, don't be limited to 2 only... I think we should change the FX research program's philosophy now."** New §0.5 added (14 subsections): dynamic/mechanism-first/data-source-agnostic search discipline; mandatory "what information could explain a temporary directional imbalance" question before every new direction; a 10-point causal-availability/data-existence checklist before closing anything BLOCKED for lack of data, paired with an explicit no-fabrication/no-misused-proxy discipline; a formal information-timing/causal-availability test (Sec 0.5.6) required of any new external variable; instruction to search outside the existing FX_H1-FX_H26 library rather than treating it as the universe of mechanisms; a preference for a stated causal path over a bare correlation; explicit confirmation the two-gate evidentiary standard is UNCHANGED and unweakened by this broadening; discovery-timeframe flexibility extended explicitly (Sec 2's v1.2 broadening covered only the execution side); an economically-motivated-only interaction discipline; expanded ledger-field requirements for any non-OHLC-dependent screen, including a data-source labeling convention (`OHLC+COT`, `OHLC+rates`, `OHLC+DXY`, etc., mirroring the sibling MNQ program's own `OHLC+MBO`/`OHLC+options` labels); and the standing Observe→hypothesize→acquire-data→causal-test→preregister→test→validate→challenge→classify→learn→next-mechanism research loop, explicitly replacing "generate another chart pattern → backtest → repeat." **§1 (ACTIVE MARKET SCOPE) updated**: the pair universe is no longer capped at EUR/USD and GBP/USD — any of the 7 already-supported majors (`downloader/instruments.py`) may be researched whenever a genuine mechanism motivates it, explicitly including a pair chosen BECAUSE it is less-studied. **§105 (CLASSIFICATIONS) extended** with a new label, **REJECTED FOR ECONOMICS** (a causally-clean, statistically real effect with no identifiable mechanism after deliberate effort), reconciled against the existing plain REJECTED (evidence actively contradicting its own proposed mechanism/direction, e.g. FX_H3/FX_H26's own usage, which is unchanged). **§108 (DATA SOURCES) extended with an honest, directly-verified inventory** (not assumed): this project's own `data/econ_calendar/` (CPI/NFP scheduled release dates, no surprise values) plus a large **read-only-reused** corpus already downloaded on this machine by the sibling MNQ/XAU-USD program (`C:\Users\USER\Desktop\MNQ-Futures-trading\data\`) — confirmed present: CFTC COT weekly leveraged-fund/asset-manager positioning for EUR/USD, GBP/USD, and USD/JPY futures; ICE Dollar Index (DXY) daily history back to 2007; US Treasury DGS10/DGS2 and TIPS-implied DFII10 real-yield series (USD side only — no Eurozone/UK/JPY sovereign-yield series exist in either project, explicitly disclosed as a genuine gap blocking any true rate-DIFFERENTIAL construction, not worked around with a fabricated proxy); VIX/VXV/GVZ; a partially-FRED-blocked high-yield credit spread; FOMC/CPI/NFP calendar dates; EPU; and narrow-coverage DAX/Nikkei daily series. Every future non-OHLC construction must state its own source, coverage window, and Sec 0.5.6 causal-availability determination in its own ledger entry. Framework-only revision — no hypothesis tested, no result altered, no variant budget consumed. |
| 1.4 | 2026-09-13 | **MAJOR RESEARCH-DIRECTION CHANGE, owner-directed, given in full as a standalone specification following the FX_H27-FX_H38 record of scattered `OHLC+X` single-source screens under v1.3's own §0.5 broadening.** New §0.6 added (31 subsections, §0.6.0-§0.6.30): a disciplined, phase-gated Macro Information / Pre-Release Pricing Research Program, built around the central question of whether pre-release evidence can determine, with useful probabilistic reliability, whether an upcoming economic release is likely to beat or miss CONSENSUS (never the exact released value) and whether the FX market has already priced that evidence. Core components: an evolving per-currency macro-evidence-state model (§0.6.2) fed by a chronological, fully timestamped/vintage-controlled evidence ledger (§0.6.8-§0.6.9); a mandatory four-layer discipline (economic direction / surprise direction / policy implication / currency implication, §0.6.4) that forbids collapsing a release into a single "good/bad" label; a four-tier source hierarchy (primary / high-quality journalism / economic calendars / X-Twitter-as-discovery-only, §0.6.7) with an explicit new/repackaged/opinion evidence-quality classification (§0.6.11); a strict three-phase structure with hard phase-gate criteria (§0.6.20) — Phase 1 builds and validates the information framework against a NAIVE-CONSENSUS BASELINE specifically (§0.6.21, the single test that decides whether Phase 1 has actually added value), Phase 2 reconstructs historical "what was knowable when" and separately studies whether/when the FX market prices that evidence (a five-outcome taxonomy, §0.6.20's own (2b)), and Phase 3 (entry/execution/costs/pair-selection/capital-sizing) begins only once Phase 1 and Phase 2 have both genuinely cleared; risk-sentiment (§0.6.14) and commodity-currency (§0.6.15) relationships explicitly tested as regime variables, never hardcoded; a daily "Daily FX Macro Map" workflow template (§0.6.17) under a strict probabilistic-language communication requirement (layered on top of the existing §106 five-kind standard); and an explicit "what this program does NOT do" list (§0.6.28) reiterating no-hindsight, no-exact-number-forecasting, no-automatic-trade-conversion, and no post-hoc hypothesis rescue. **Scope of the change, explicitly bounded (§0.6.0)**: no existing hypothesis (FX_H1-FX_H38, any status) is reopened, altered, or invalidated — all stand exactly as already classified in `reports/RESEARCH_LEDGER.md`, per §109's own reopening policy. The sibling MNQ/XAU-USD program is entirely unaffected. **What changes is active-priority emphasis, not the underlying §0.5 philosophy** (§0.5.14 updated with a pointer to this section): further one-off `OHLC+X` technical/macro-proxy screens in the FX_H-numbered style are de-prioritized until §0.6's own Phase 1 blueprint (§0.6.30 — currency information maps, release maps, a concrete source registry, the evidence-ledger/macro-state-history schemas, the daily-workflow template in actual use) is properly established; this blueprint is intended to live as dedicated files under `reports/`/`data/`, not pasted into this document, mirroring this project's own standing practice that RESEARCH_RULES.md governs method while dedicated files carry evolving content. Header version and active-track banner updated to reflect this as the current research priority. Framework-only revision — no hypothesis tested, no result altered, no variant budget consumed. |
| 1.5 | 2026-09-15 | **Owner-directed sharpening, given directly after the daily workflow logged a CFTC COT positioning reading as though it described current market state: "we get COT data but it's delayed, right? ... we should also be accumulating every day... when we get delayed things, opportunities have already gone."** New §0.6.31 added: formalizes the distinction between a data point's own AS-OF date (the moment/period it actually describes) and its PUBLICATION date (when it first becomes knowable) — a genuinely different concept from §0.6.8's own revision/vintage discipline, since a never-revised, first-release figure can still be structurally stale the instant it publishes (COT's own ~3-day Tuesday-close-to-Friday-publication gap is the flagship example, alongside the Beige Book, weekly jobless claims, ADP/JOLTS, "advance"/"preliminary" official estimates, and monthly business/consumer-confidence surveys already in active use on this program). Two standing disciplines follow: **(1)** every evidence-ledger entry for such a source must record both dates explicitly (as-of date in `pub_date`/`pub_time`; the source's own known publication lag, stated as a concrete duration, in `vintage_note`) and must never phrase a lagged reading in present tense as describing "now" — always "as of [the as-of date]"; **(2)** the standing daily workflow (§0.6.17) must check for a fresh release of every such recurring series on every session it runs, exactly as it already checks for fresh news, logging each new release as its own new ledger entry (never overwriting or replacing the prior one) so the full accumulated trajectory of the series is on record by the time the event it bears on actually arrives — the same discipline already applied to market-implied-probability trends, now made explicit and mandatory for every publication-lag source. Generalizes to any future data source sharing the same structural property (publication date lags as-of date by a materially informative amount), not just COT. No existing evidence-ledger entry is deleted or reclassified by this revision — entries already logged under the old, less explicit convention stand as historical record; the sharpened discipline governs entries from this point forward. `EVIDENCE_FRAMEWORK.md`/`DAILY_WORKFLOW_TEMPLATE.md` flagged for a concrete update reflecting this the next time either is revised. Framework-only revision — no hypothesis tested, no result altered, no variant budget consumed. |
| 1.6 | 2026-09-15 | **Same-day clarification of §0.6.31 (v1.5, above), given after the owner reviewed the first draft and sharpened its own intent: "we are learning to anticipate things, have leading things as we get raw or primary data every day, and that's what gives us opportunities... we trade in the direction because we know in advance where things are heading. We don't have to be always 100% correct."** The v1.5 draft's own "never a live, actionable signal" phrasing undersold, and risked being read as discouraging, the actual intended use of a lag-structured series' own accumulated trend — corrected, not retracted: a single lagged reading's own literal number is stale the moment it is checked and must never be described as current, but the ACCUMULATED TREND built from successive readings is precisely the same kind of forward-looking, anticipatory input every other evidence source in this program's own ledger exists to provide (§0.6.1/§0.6.10), and using it to inform today's own anticipation of an upcoming release or decision is the intended use, not a misuse. Added an explicit validation-loop requirement, generalizing §0.6.20's own Phase 2 (2a)/§0.6.21/§0.6.22 specifically to lag-sourced evidence: once the event a lag-structured trend was accumulated to anticipate has actually happened, score what the trend implied beforehand against the real, non-delayed outcome, judged by the same probabilistic standard already governing the framework as a whole (beat a naive consensus-only baseline more often than not, §0.6.21 — never required to be right every single time) rather than discarded over any single after-the-fact miss. No existing evidence-ledger entry is affected; this sharpens how §0.6.31 itself is understood and applied going forward, on the same day it was introduced. Framework-only revision — no hypothesis tested, no result altered, no variant budget consumed. |
| 1.7 | 2026-09-16 | **Owner-directed structural expansion, given as a full 12-point specification after reviewing this program's own first cycle of daily evidence-gathering (105+ same-day passes, 144 evidence rows, two independently-caught "Fed already hiked" false positives on the same live decision) and asking directly whether CPI and other releases — not just the four headline central-bank decisions — were genuinely being anticipated.** Seven new subsections added, §0.6.32-§0.6.38, all built strictly on top of the existing 8-currency × 6-dimension foundation (§0.6.2/§0.6.5/§0.6.19), which is explicitly NOT replaced, superseded, or duplicated: **§0.6.32** formalizes a living, comprehensive upcoming-release calendar across all eight currencies and every major release type (CPI/PPI/NFP/unemployment/wages/GDP/retail-sales/PMI/central-bank decisions/etc.), checked on every pass for whether enough evidence exists to form a pre-release anticipation (using the existing §0.6.3 four-way vocabulary — stronger/weaker/in-line/insufficient-evidence — never an exact-number forecast). **§0.6.33** adds a timestamped, append-only pre-release anticipation record (distinct from the macro-state-history's own REPLACE convention) with an absolute freeze rule: once a tracked release's outcome is genuinely confirmed, its own final pre-release version is frozen permanently and never retroactively edited, any hindsight realization going instead into the new event-validation ledger as a separately-dated entry — a concrete sharpening of the existing §0.6.22 anti-hindsight discipline. **§0.6.34** adds a living weekly macro heatmap across all eight currencies, distinguishing confirmed evidence / interpretation / anticipation / unresolved uncertainty, updated through the week rather than written once. **§0.6.35** elevates the daily-workflow's own existing currency-ranking item into its own explicit deliverable (the daily currency-strength/weakness map), showing what changed since the prior day and explicitly refusing to manufacture a ranking or a difference the evidence does not actually support. **§0.6.36** adds the daily pair-watchlist, translating currency divergence into a filtering stage ("does this pair deserve technical attention today," never buy/sell) — a pair with no genuine divergence is explicitly marked as such rather than forced onto the list. **§0.6.37** operationalizes §0.6.20's own Phase 2(a)/§0.6.21 validation methodology as a concrete, standing, append-only ledger populated the moment each tracked event resolves (pre-release anticipation → actual result → match/mismatch → hindsight-free explanation), rather than left as a description of future work with no mechanism to actually capture the raw material as it happens. **§0.6.38** ties §0.6.32-§0.6.37 into one explicit pipeline (global evidence → weekly heatmap → daily currency map → relative divergence → daily pair-watchlist → technical setup search → technical entry/stop/target research → independent validation), restates the macro-direction/policy-outcome/market-reaction three-way separation with a now-real lived example (RBNZ's own Sept 2 hike, correctly anticipated in direction, while NZD weakened on softer guidance — direct confirmation of why §0.6.4/§0.6.20(2b)'s separation is load-bearing, not merely theoretical), and restates a six-stage evidence→interpretation→anticipation→market-observation→technical-hypothesis→trading-conclusion auditability chain in which no later stage may contaminate an earlier one. **§0.6.17's own daily-workflow list items (4) and (7)/(8) updated to point to §0.6.35/§0.6.32-§0.6.33/§0.6.36 respectively rather than duplicate their own specification in miniature** — a cleanup, not a scope change, to keep the daily-report template internally consistent with the newly-named deliverables it already implied. **§0.6.29's own standing research loop sharpened** with the explicit per-pass question checklist the owner specified (what changed / which currency / which dimension / strengthen-or-weaken / contradiction / anticipation-change / divergence-change / watchlist-change) — the same loop, made concrete enough to actually check against. Six new dedicated files specified for creation under `reports/macro_program/` (`UPCOMING_RELEASE_CALENDAR.md`, `PRE_RELEASE_ANTICIPATION_LOG.csv`, `weekly/[date]_HEATMAP.md`, the daily currency map (folded into the existing daily report per §0.6.35), `daily/[date]_PAIR_WATCHLIST.md`, `EVENT_VALIDATION_LEDGER.csv`) — this document governs the method, per this project's own standing practice (§0.6.5); the files themselves carry the evolving content. No existing hypothesis, evidence-ledger entry, or macro-state-history row is altered, reopened, or invalidated by this revision — every prior entry stands exactly as logged, and the new layers apply going forward from this point. Framework-only revision — no hypothesis tested, no result altered, no variant budget consumed. |
| 1.8 | 2026-09-17 | **Owner-directed deep philosophical sharpening, given in full as a detailed restatement of this program's own central purpose after the framework had already begun producing real validation results (VAL-001 through VAL-004).** Four new subsections added, §0.6.39-§0.6.42, all extending rather than replacing the existing §0.6 discipline. **§0.6.39** ("look beneath the headline release") elevates §0.6.6's own leading-indicator cataloging into this program's own standing default lens: every headline release is itself the end product of underlying, earlier-available information that the people who produce and respond to it were already watching — the research question is "what would a forecaster/analyst/central-bank-official/market participant currently forming a view actually be looking at right now," and every evidence item should be tagged by how close it sits to that raw underlying layer versus a synthesized expectation or the eventual official output itself. **§0.6.40** extends §0.6.31's own publication-lag mechanics with a causal layer specific to positioning data (COT and any comparable derived/lagging series): a COT report is not a primary fact but a lagging, aggregated OUTPUT of participants (hedgers, corporates, funds) who already reacted to raw information before the report reveals what they did — the new research question is whether that SAME underlying information stream can be identified and tracked to anticipate the next report's own direction, not merely accumulate its own trend after each stale reading. **§0.6.41** states directly, as its own principle, the single clearest expression of why this program exists: the announcement is not the beginning of the opportunity, often the least informative moment in the whole process rather than the most — a day with no scheduled release is not a quiet day, since the underlying information landscape can still be moving while nothing yet forces a full repricing, and research effort must not be allocated based on whether a release happens to be scheduled that day. **§0.6.42** substantially extends §0.6.20's own Phase 2(a) historical-reconstruction description from isolated event-by-event backtests into a full day-by-day reconstruction of the continuously-evolving evidence ledger and macro-state history across a genuine historical window — explicitly disclosing that live web search makes the anti-hindsight discipline (§0.6.22) a harder problem for the past than the present (search results for old events are contaminated by everything published since), with a concrete mitigation: only use sources DATED BEFORE the historical event or period they bear on, and mark any item without a genuinely dated pre-event source as unreliable and excluded, never approximated from hindsight. Small cross-reference cleanup at §0.6.6 pointing to §0.6.39. No existing hypothesis, evidence-ledger entry, macro-state-history row, or validation-ledger entry is altered by this revision — every prior entry stands exactly as logged; the sharpened lens governs evidence-gathering and historical-reconstruction work from this point forward. Framework-only revision — no hypothesis tested, no result altered, no variant budget consumed. |
| 1.9 | 2026-09-17 | **Owner-directed reversal, given after a direct request to recheck the v1.8 update against the owner's own full original message — a genuine gap was found and confirmed by the owner: "yes update all well remember were these."** Two real gaps identified on rereading. **(1) §2 fully rewritten** (retitled from "INTRADAY REQUIREMENT" to "EXECUTION TIMEFRAME — DETERMINED BY THE RESEARCH, NOT ASSUMED IN ADVANCE"): the original v1.0 hard requirement ("final deployable objective is intraday") and its own v1.2 relaxation ("up to 4 hours") directly contradicted the owner's own explicit v1.8-era statement — *"There is no assumption in advance that the eventual strategy must be scalping, intraday, swing trading, or any other particular timeframe. The research itself should determine what works, if anything works at all"* — which had been captured in §0.6.38's pipeline description but never reconciled against §2's own standing hard constraint. §2 now states plainly that no timeframe is assumed, preferred, or ruled out in advance, for discovery OR final deployment; what remains unchanged regardless of timeframe: realistic/followable execution, no lookahead (§57), any overnight/multi-day hold must be a deliberate tested feature (not an accident), and realistic costs still govern deployability (§52-§53). The original v1.0/v1.2 text is not deleted — both are already preserved verbatim in their own original revision-log rows above (1.0, 1.2) and referenced from the new §2 text, consistent with this document's own standing "never silently rewrite" practice (§111). **Cascading consistency edits** (the intraday assumption was found baked into more than just §2): the document's own title ("FX Advanced Intraday Edge Discovery Program" → "FX Advanced Edge Discovery Program"), the header's own "Primary objective" line, and §0's own CENTRAL MISSION (both the opening purpose statement and the "final objective is a selective intraday FX strategy" line) all updated to remove the hard-coded intraday assumption and point to §2. Smaller cross-reference/wording touch-ups at §0.5.10 (discovery-vs-execution-timeframe note), §0.6.38 (the illustrative "intraday structure on USD/CAD" example generalized to "whatever timeframe the mechanism implies"), §82/PRIORITIZATION (scoring item 6, "potential intraday relevance" → a timeframe-neutral "clarity of the realistic execution profile the mechanism implies"), and §46/SMALL MOVES ARE VALID (its own illustrative pip-size list now explicitly timeframe-neutral). **(2) §0.6.35 and §0.6.34 extended** with an explicit multi-day-reinforcement-tracking discipline, given directly: *"A currency that continues to receive strengthening information over several days may become increasingly important, while another currency may gradually weaken as negative information accumulates."* The daily currency map (§0.6.35) must now track, per currency per dimension, how many consecutive research days have shown same-directional evidence, and surface that streak explicitly alongside (not instead of) the already-required single-day delta — a currency's fourth consecutive hawkish-reinforcing day is a materially different situation from a single-day surprise, even if both show the same label in isolation; this is a derived view computed from the existing `macro_state_history.csv`, not a new field forced into that ledger's own schema. The weekly heatmap (§0.6.34) correspondingly now distinguishes a week of sustained reinforcement from a reversed or choppy one, not only Friday's own final position. No existing hypothesis, evidence-ledger entry, macro-state-history row, or validation-ledger entry is altered by this revision — every prior entry stands exactly as logged; the sharpened, now-internally-consistent framework governs research and reporting from this point forward. Framework-only revision — no hypothesis tested, no result altered, no variant budget consumed. |
| 1.20 | 2026-09-20 | **Owner-directed pair-scope extension, given directly after asking "but why nothing are we getting?"** — an honest status check answered directly: FX_H45-53 found 5 genuine, replicating statistical effects (of 9 screens) on EUR/USD+GBP/USD, but every directional one sits below the real spread cost on these two specific pairs — a structural, not a search-quality, finding, since EUR/USD (0.41bp) and GBP/USD (1.16bp) are among the tightest-spread, most efficiently-arbitraged pairs in the entire universe. Owner chose, via AskUserQuestion, to extend the already-verified strongest constructions to the remaining five majors (USD/JPY, AUD/USD, USD/CAD, USD/CHF, NZD/USD) rather than keep grinding the same two pairs or pivot to execution engineering. §0.7.5 updated with the full reasoning and the pair-transfer convention (§93) governing how re-tests on new pairs are reported. USD/JPY already has full 2015-2025 data; downloads for the other four kicked off the same session. Framework-only revision — no hypothesis result altered by this entry itself; the actual pair-transfer tests are separate, dated FX_H entries. |
| 1.19 | 2026-09-20 | **Named the redirect explicitly, owner-reconfirmed the same day: "lets do the quantitative trading instead of fundamental trading or trying first fundamental... we are going to do the quantitative trading extensively, right?"** Not a new decision — the same §0.7 redirect, given its own explicit terminology and a confirmation of scale/durability. New §0.7.7 added: names the FX_H-numbered track (§§1-111, §0.7) as QUANTITATIVE and §0.6 as FUNDAMENTAL for use throughout this document going forward; states explicitly that "extensively" means §0.6 is not a default fallback between quantitative screens, not alternated with on a cadence, and not reached for merely because a run of quantitative screens closes NULL/cost-rejected (exactly what the immediately-preceding FX_H45-48 round produced — the owner's own response was to commit further to quantitative work, not pivot back) — a long NULL/cost-rejected run is handled per the document's own existing §0.5.13/§71 discipline (search a different quantitative family/source), never as a reason to resume §0.6 by default. Resuming §0.6 still requires the same kind of genuine, explicit, forward-looking owner decision that paused it. Header updated: "Approach" line added stating the quantitative/fundamental distinction explicitly at the top of the document, "Primary objective" and "Active research track" lines updated to reference it. Framework-only revision — no hypothesis tested, no result altered, no variant budget consumed. |
| 1.18 | 2026-09-20 | **First round of Discovery-phase work under the reactivated §0.7 framework — Phase A baseline, then two pre-registered Phase B tests (FX_H45, FX_H46), run immediately after v1.17.** **Phase A** (`scripts/phase_a_baseline_eurusd_gbpusd.py`, `reports/phase_a_baseline/PHASE_A_BASELINE_RESULTS.md`): per-pair baseline for EUR/USD and GBP/USD, 5-minute bars, full 2015-2025 sample, 5/15/60-minute horizons, broken out by session and by half. Establishes the reference "no edge" shape (pooled win rates converge to ~49-50%, MFE/MAE at parity ~1.00-1.01, real spread costs quantified) and surfaces one striking session-level pattern purely descriptively: the Tokyo/Asian session shows a monotonically-strengthening upward drift (USD weakening) on both pairs at every horizon, disclosed explicitly as an observation requiring a proper split-tested Phase B screen before being treated as anything. **FX_H45** (Tokyo/Asian session drift, `reports/PHASE_B_TOKYO_SESSION_DRIFT_PREREGISTRATION.md`, pre-registered before any split result was seen): a genuine, clean two-gate PASS on the gross effect — 8 of 8 cells (2 pairs × 2 horizons × 2 blocks) significant, same sign, validation STRONGER than development in every cell (the opposite of this program's own repeatedly-documented "real dev effect fades in validation" shape) — but net of the corpus's own real spread, which is structurally 2-2.7x wider during Tokyo hours specifically (thin Asian-session liquidity), every single cell is decisively negative. **Classified: statistical existence CONFIRMED, decisively; tradability REJECTED, decisively** — a structurally endogenous cost problem (the event's own defining condition mechanically widens the cost of trading it), not a power limitation. **FX_H46** (Tokyo→London-open momentum carry, `reports/PHASE_B_TOKYO_LONDON_CARRY_PREREGISTRATION.md`, the natural, independently-motivated follow-up asking whether FX_H45's own drift persists into London's own cheaper-spread session): **a critical day-boundary construction trap was caught and proactively verified before writing any join logic** — Tokyo-session bars for a given UTC date fall chronologically AFTER that same date's own London bars, so the causally correct pairing is Tokyo(date D)→London(date D+1), not same-date, exactly the class of bug already documented as critical in a sibling project; a direct timestamp-ordering check (0 violations across ~200 date-pairs per currency) confirmed the join before trusting any result. **Result: a clean, decisive NULL** — no cell independently significant at the primary 60-minute horizon on either pair, signs flip between development and validation, and any cost-net-significant cell is negative. **Classified NULL** — a genuinely informative result, sharpening rather than merely extending FX_H45: the Tokyo-session drift does not appear to reflect information that persists once London's own deeper liquidity opens, consistent with a within-session, liquidity-structural mechanism (thin-liquidity flow specific to the Tokyo window) rather than a genuine informational edge. Neither FX_H45 nor FX_H46 consumed any variant budget (§109 — no FX-Majors-trading pair has ever had a formal per-pair budget declared; both are Discovery-phase screens). **A third screen run the same round, FX_H47 (range compression → directional breakout, `reports/PHASE_B_COMPRESSION_BREAKOUT_DIRECTION_PREREGISTRATION.md`)** — a genuinely fresh mechanism family (VOLATILITY lens, testing the DIRECTIONAL question this program's own prior FX_H5/FX_H17 magnitude-only volatility-persistence findings never addressed). Detection logic verified against a synthetic boundary case first (a first attempt using pure IID noise for the "compression" period incorrectly produced zero detections near an engineered breakout — an artifact of that specific synthetic test's own construction, not a real bug; a corrected synthetic test with a genuinely sustained flat patch correctly detected the engineered breakout within 2 bars, correct direction, before any real-data run was trusted). **Result: a genuine, largely two-gate-passing REVERSAL/FAILURE finding, not continuation** — win rate significantly below 50% in all 8 cells (2 pairs × 2 horizons × 2 blocks, p≤0.01 everywhere), confirming the classic "fakeout" account over the popular breakout-continuation belief. **Net of the corpus's own real spread, tested in the economically correct (fade) direction**: 7 of 8 cells decisively negative, the one exception essentially exactly zero (not positive) — the modest gross reversal edge (0.10-0.60bp) is smaller than ordinary real spread costs (~0.4bp EUR/USD, ~1.2bp GBP/USD) in nearly every cell. **Classified: statistical existence (reversal account) CONFIRMED; tradability REJECTED in both directions** — unlike FX_H45's own structurally endogenous cost problem, this is closer to an ordinary magnitude/power limitation (a real, replicated tendency simply too small to clear an ordinary transaction cost). Not logged against any variant budget. Full pytest suite reconfirmed 15 passed after every edit. **A fourth screen, FX_H48 (intraday VWAP deviation, `reports/PHASE_B_VWAP_DEVIATION_PREREGISTRATION.md`)** — checked against all 44 existing FX_H hypothesis filenames first; none test VWAP distance. Construction verified against a hand-computed 6-bar synthetic series (exact match) before real-data use. **Result: a decisive NULL on this program's own largest Discovery-phase sample to date (~81,000 events/pair)** — win rate nominally significant in several cells but the magnitude metric never significant in any of 8 cells (best p=0.150), some point estimates even wrong-signed despite a significant win rate in the same cell — a textbook instance of this program's own standing "a win rate alone is never sufficient" discipline. Net of real spread, decisively negative everywhere. **A fifth screen, FX_H49 (intraday 5-minute bar streak persistence, `reports/PHASE_B_INTRADAY_STREAK_PERSISTENCE_PREREGISTRATION.md`, run under `/loop` dynamic-mode autonomous continuation per the owner's own "go and never stop" instruction)** — a trend-family candidate, checked first against FX_H18 (daily-close streaks only) to confirm this intraday-bar-level construction is genuinely distinct. Streak-detection logic verified against a hand-designed synthetic sequence (exact match) before real-data use. **Result: the cleanest two-gate pass this program's own history has produced** — all 8 cells (2 pairs × 2 horizons × 2 blocks) significant on win rate (p=0.000 everywhere) AND on continuation-signed magnitude (p≤0.002 everywhere), decisively confirming REVERSAL (a 3-bar streak predicts pullback, not continuation), matching the sibling MNQ program's own repeated finding. **Fade-direction net-of-cost, computed and tested explicitly: decisively negative in all 8 cells, every one individually significant** (p≤0.016) — the gross edge (0.10-0.41bp) smaller than real spread (0.36-1.16bp) everywhere. **Classified: statistical existence CONFIRMED decisively on every metric; tradability REJECTED decisively in both directions** — the strongest possible demonstration that overwhelming statistical significance does not by itself imply a tradable edge. **A sixth screen, FX_H50 (spread spike direction, `reports/PHASE_B_SPREAD_SPIKE_DIRECTION_PREREGISTRATION.md`)** — the first EXECUTION/MICROSTRUCTURE-family candidate this round (§0.7.1 item 4), checked first against FX_H26 (which conditions an already-defined extreme move on spread level, distinct from using the spike itself as the trigger). Directly motivated by a sibling MNQ/XAU-USD program's own already-documented analogous construction (spread-spike-direction), which found decisive gross significance but rejection via a structurally endogenous cost mechanism — this screen checks whether that same shape replicates on FX. Detection logic verified against a synthetic series with a forced 10x spread spike before real-data use. **Result: another clean two-gate REVERSAL pass (win rate p=0.000, magnitude p≤0.008, all 8 cells, same sign)** — but this time net-of-cost is decisively negative in BOTH the continuation AND fade directions in every single cell (all p=0.000), confirming the anticipated structurally endogenous cost mechanism: the event is defined by an abnormally wide spread, so the real cost at the trigger bar is itself hugely inflated (0.9-4.2bp, several times the pooled averages), making no direction of the trade viable regardless of the gross tendency's own reality. **Classified: statistical existence CONFIRMED decisively; tradability REJECTED decisively in both directions** — confirms this exact failure pattern genuinely replicates on FX, not merely on the sibling program's own instruments. **A seventh screen, FX_H51 (lagged/delayed-entry spread spike, `reports/PHASE_B_LAGGED_SPREAD_SPIKE_PREREGISTRATION.md`)** — the specific, independently-motivated follow-up FX_H50 itself flagged in advance (explicitly not a rescue, §0.7/§87): does the reversal signal survive a one-bar-delayed entry, avoiding the spike bar's own endogenously-inflated spread? A genuine cost-calculation bug was caught and disclosed before trusting the result (the first run double-counted the round-turn cost, entry spread plus forward-window spread; caught because the resulting net figures were internally inconsistent with the whole premise of testing cost reduction; fixed to the established single-spread-crossing convention and re-run). **Result: the effect decays to near-nothing after one bar** — win rate essentially at chance in most cells, gross magnitude collapses an order of magnitude (0.04-0.16bp vs. FX_H50's own 0.2-0.4bp), no consistent dev+validation two-gate pass on any metric, net-of-cost still decisively negative in all 8 cells even after the fix. **Classified: statistical existence weak/inconsistent; tradability REJECTED** — a genuinely informative, non-rescuing confirmation that FX_H50's own reversal is concentrated almost entirely in the spike bar's own immediate aftermath and dissipates within one bar; FX_H50's own classification stands unaffected. **An eighth screen, FX_H52 (volume clustering ratio → forward realized volatility, `reports/PHASE_B_VOLUME_CLUSTERING_VOLATILITY_PREREGISTRATION.md`)** — the first MAGNITUDE-ONLY candidate this round (§0.7.1 item 3), checked first against FX_H5 (range-based, structurally distinct from this activity/volume-based Fano-factor construction). Directly motivated by an already-validated analogous classifier on a sibling MNQ/XAU-USD program. Labeled `OHLC+volume(broker-specific)` per §23. Forward-realized-volatility computation verified against a hand-computed synthetic case before real-data use. **Result: a decisive, clean two-gate PASS on all 8 cells (p=0.000 everywhere), same sign throughout, on this program's own largest sample sizes to date (~370K-445K observations/cell)** — high-clustering tercile's own forward realized volatility exceeds low-clustering's by 12-44% in every cell, if anything stronger in validation than development. **Classified: PROMISING/EXPLORATORY (magnitude only)** — the first clean, non-cost-rejected, non-NULL result this entire round has produced (magnitude claims don't require a directional cost check). Now available as a future conditioning variable, not itself a trading signal. **A ninth screen, FX_H53 (real spread level → forward realized volatility, `reports/PHASE_B_SPREAD_LEVEL_VOLATILITY_PREREGISTRATION.md`)** — a second magnitude-only candidate, using FX's own real spread data directly (distinct from FX_H52's volume-based Fano factor, and from FX_H26/50/51's own spread-as-conditioning/spike uses). Both directions (leading vs. reactive/mean-reverting) stated with genuine equal seriousness in advance. Reused FX_H52's own already-verified forward-realized-vol computation unchanged (§110 — no re-verification needed for genuinely reused logic). **Result: a decisive SIGN FLIP between development and validation on both pairs, both horizons** — development confirms reactive/mean-reverting (high spread → lower forward vol, all p=0.000), validation confirms the opposite leading account (high spread → higher forward vol, all p=0.000) — every cell individually massively significant, not a power problem, matching this program's own established "real, high-powered, sign-unstable relationship" signature of genuine regime instability. **Classified: NULL, decisively, despite overwhelming per-block significance** — a clean, informative contrast to FX_H52's own robust, consistently-signed result; a reasonable (not further-tested) explanation offered: the raw spread level's own baseline has plausibly shifted structurally over 2015-2025 as electronic liquidity provision matured, unlike FX_H52's own inherently self-normalizing variance-to-mean construction. **A pair-transfer test, FX_H49 on USD/JPY (`scripts/fx_h49_pair_transfer_usdjpy.py`, §93)** — the first of the v1.20 pair-scope extension. A genuine methodological correction caught and disclosed before running: the established "bp" convention (raw price diff × 10000) approximates true basis points for EUR/USD and GBP/USD but would badly overstate them on USD/JPY (priced ~110-160) — corrected to true percentage-based bp for genuine cross-pair comparison, verified via direct sanity check. **Result: reversal replicates (win rate p=0.000 all 4 cells) but weaker/less consistent than EUR/USD-GBP/USD (validation magnitude not significant); fade-direction net-of-cost remains decisively negative in all 4 cells.** USD/JPY's own pooled spread (0.48 true-bp) turns out comparable to, not meaningfully wider than, EUR/USD's — it's one of the "big three" most liquid pairs, not a genuinely less-crowded instrument, so no edge-to-cost improvement was really expected. Sharpens rather than undermines the extension strategy — the four genuinely less-liquid majors (AUD/USD, USD/CAD, USD/CHF, NZD/USD) remain the real test, downloads in progress (slow, Dukascopy rate-limited). **A Stage 2 execution-engineering test on FX_H49, given directly in response to "what can we do to get strategy? please"** — since FX_H49's own cost-rejection is an ordinary magnitude limitation (not structurally endogenous) on a fade/reversal trade specifically, tested whether realistic passive (limit-order) execution, not just market-order execution, changes the tradability verdict. Pre-registered three disclosed cost scenarios (full/half/zero) with an explicit, honest disclosure of what is NOT modeled (fill probability, adverse selection, latency) — see `reports/FX_H49_STAGE2_PASSIVE_EXECUTION_PREREGISTRATION.md`. **Result: the realistic half-cost scenario does NOT rescue this candidate** — GBP/USD stays decisively negative in every cell; EUR/USD only reaches non-significance (never significantly positive) in 2 of 4 cells. Only the fully idealized zero-cost scenario (unrealistic upper bound) clears the bar. **Classified: execution refinement alone does not produce a viable strategy here — the problem is the SIZE of the edge (0.10-0.41bp gross), not how it's paid for.** An honest, decisive, useful negative result. **A second, independent "get strategy" attempt, given directly after the first (passive execution) failed to rescue FX_H49**: pairing FX_H49 with FX_H52's own already-validated clustering-ratio classifier, asking whether a specific clustering regime identifies a sub-population with a genuinely larger edge. Pre-registered in full, both directions stated equally: `reports/FX_H49_CLUSTERING_CONDITIONING_PREREGISTRATION.md`. **Result: NULL, decisively — all 24 cells (2 pairs × 2 horizons × 2 blocks × 3 terciles) show negative net-of-cost returns, no stable ordering by regime.** **Two independent, well-motivated rescue attempts on FX_H49 have now both failed cleanly — per this program's own standing discipline against searching for a third without fresh motivation, FX_H49 is now closed as a strategy candidate in its current form (its own Discovery-phase finding stands unchanged as valid research).** Eleven full Discovery-phase screens, one pair-transfer test, and two Stage 2/conditioning diagnostics closed this session following the v1.17-1.20 redirect. |
| 1.17 | 2026-09-20 | **MAJOR RESEARCH-DIRECTION REDIRECT, owner-directed, given in full after being asked directly for an honest status assessment following v1.16's own labor-level holdout: "but anything we are achieving? give me the status and honest."** The honest answer given and accepted: six increasingly rigorous tests on USD (pilot→replication→regime test→robustness sweep→decomposition→frozen holdout) progressively showed the 2023-2024 signal does not generalize — a genuine, valuable negative-to-mixed result, but not progress toward a working strategy, and further currency-by-currency repetition of the same macro-state mechanism would likely reproduce the same shape rather than a different answer. **Owner's own redirect, given as a detailed, structured specification: "the important thing now is to change the search strategy, not just run more versions of the same idea... I would not respond by saying 'try another 100 macro indicators.'"** New §0.7 added (7 subsections, §0.7.0-§0.7.6): **§0.6 is PAUSED, not closed** (mirrors exactly how §0.6.0 itself paused the FX_H track on 2026-09-13) — nothing in §0.6 is reopened, altered, or invalidated, `HRECON-USD-2023` and its five addenda stand exactly as recorded, and the live daily-evidence workflow may continue running at low effort in the background. **Active priority reverts to the FX_H-numbered mechanism-discovery track (§§1-111)** — reviewed first and found to ALREADY contain almost the entire operational framework the owner's redirect calls for (§76 direction/magnitude/timing, §77 the scalp viability gate, §78 edge→signal→entry→risk→exit, §79 edge/signal/strategy separation, §80 mechanism families, §104 strategy quality hierarchy) — §0.7 sharpens four specific things within it rather than replacing it: **(1)** four sources of edge stated explicitly as a required ledger field going forward — directional (§76, mostly null so far on both the old FX_H track and all of §0.6), conditional (§80 re-read as a conditioning framework, not standalone bets), magnitude/behavioral (§76's existing category, elevated to co-equal target), execution/microstructure (shortest-horizon, genuinely testable on this project's own 1-minute bid/ask corpus without needing order-book depth it doesn't have); **(2)** an explicit, binding instruction to stop requiring directional probability above 50% before anything counts — the machinery already existed at §77 (MFE/MAE/target-before-stop/expectancy, only one of sixteen factors being raw directional probability) but was not being used as the FIRST question asked of a new candidate; **(3)** an explicit three-phase operational sequence (Phase A: per-pair baseline before searching for anything conditional; Phase B: conditional-asymmetry search via pre-registered families only, reusing §80's own ten families read through price-structure/volatility/time/trend lenses, §0.5.11's own "economically-motivated interactions only" rule unchanged and binding; Phase C: full expectancy picture — E[R], E[MFE], E[MAE], P(target-before-stop), T_target — computed on every Phase-B survivor before raw hit-rate is even asked about) — restating, as a named sequence, discipline already scattered across §58/§85-90/§77; **(4)** an explicit discovery-to-strategy pipeline (raw market behavior → statistical anomaly → replication → robustness → economic/cost test → execution rule → strategy) extending §78's own existing diagram, guarding against "a beautiful backtest becomes the objective." **§0.7.5 scopes active search to EUR/USD and GBP/USD first** (this project's own most-developed pairs, §1's own existing prioritization, unchanged — XAU/USD remains explicitly out of scope per §1, not reopened by this redirect) before extending to the other five majors, and explicitly states that exhausting several genuinely distinct families through the full Phase A-C sequence with nothing surviving is itself a valid, complete, reportable result per §0.6.20/§71 — not license to search harder within the same narrow space. **§0.5.14's own "current priority" pointer superseded again** (§0.7.6) — neither it nor §0.6.0's own pointer is deleted, both remain accurate historical record. Header version, active-market objective line, and active-research-track banner all updated. No existing hypothesis, evidence-ledger entry, macro-state-history row, or validation-ledger entry under §0.6 is altered by this revision — every prior entry stands exactly as logged; this revision changes where active research effort goes next, not what any past result says. Framework-only revision — no hypothesis tested, no result altered, no variant budget consumed (no pair has ever had a formal per-pair budget declared under this project, per §109 — the FX_H track has been Discovery-phase throughout). |
| 1.16 | 2026-09-20 | **Owner-directed continuation of v1.15's own diagnostic decomposition: a frozen, pre-registered holdout test of its sharpest finding — does the labor dimension's own LEVEL carry persistent USD-directional information on genuinely unseen years — given as a precise 5-point methodology** (*"Freeze everything learned so far... No new weights. No changing the decay because of 2023-24... Pre-register a USD holdout test... using years that have not been used to discover the labor finding... Test the original full state alongside it, so we can see whether labor actually adds information or merely explains the earlier result"*). Pre-registered in full first (`reports/HISTORICAL_RECONSTRUCTION_LABOR_LEVEL_HOLDOUT_PREREGISTRATION.md`) — every parameter frozen exactly as originally specified, tested on 2015-2018 (never used to discover the labor/level finding; disclosed as previously used once for a structurally different regime-classification question on the full combined score, not circular for this specific hypothesis). Labor-only tested side by side with the original full_combined state, as instructed. **DXY-only** — the combo measure's own 2015-2018 GBP/USD+USD/JPY download was still completing in the background; disclosed per the pre-registration's own contingency rather than awaited a second time. **Result: does NOT confirm the labor-level hypothesis as a stable, generalizable relationship.** Across the 4 holdout years, labor_only produces exactly one significant, correctly-signed cell (2015 weakening, p=0.018) and one significant, WRONG-signed cell (2016 weakening, p=0.024) — a genuine contradiction, not merely an absence of confirmation; 2017/2018 show no significant result either way. Labor tracks the full_combined construction closely in 3 of 4 years, diverging modestly in 2017. **Honest verdict, directly answering the owner's own question**: this looks more consistent with 2023-2024 having been an unusually clean labor regime than a persistent, generalizable labor-state relationship — a genuinely valuable negative result, reported with equal weight to a positive one, per this program's own standing discipline. Outstanding, disclosed: the combo-measure cross-check, to be appended once the background download completes. Full detail: `reports/historical_reconstruction/LABOR_LEVEL_HOLDOUT_RESULTS.md`. No existing hypothesis, evidence-ledger entry, macro-state-history row, or validation-ledger entry is altered by this revision. |
| 1.15 | 2026-09-20 | **Owner-directed redirect away from a EUR extension, toward a diagnostic decomposition of the already-frozen USD result — given in full, with an explicit, binding methodological constraint: "Because the 2023-2024 concentration was discovered after looking at the results, we should not now invent a new model specifically designed around 2023-2024... No new weighting. No parameter tuning. No new regime definition." Pre-registered in full first** (`reports/HISTORICAL_RECONSTRUCTION_DIAGNOSTIC_DECOMPOSITION_PREREGISTRATION.md`) — every number in this work re-aggregates z-scores already computed and saved to disk by the earlier reconstruction scripts; nothing is re-scored, no parameter retuned. **Dimension-level decomposition** (the owner's own requested table, growth/inflation/labor × 2019/2021/2022/2023/2024): growth alone reproduces the clean 2019/2021-wrong vs. 2022-2024-correct split almost exactly (5/5 years match direction) but never reaches individual significance; inflation does NOT support the pattern — it is the ONE dimension correctly signed in 2019 (the year the combined score is most wrong) and wrong-signed across 2021-2023; labor carries the only individually-significant dimension-level cells anywhere in this decomposition (both labels, 2024). **2019's own robust counter-signal is not attributable to a single bad dimension** — growth and labor are both wrong-signed in 2019 while inflation alone is correct, meaning growth and labor jointly outvote a correctly-signed inflation contribution. **Event-type sub-family decomposition**: labor's own 2024 significance is genuinely broad-based (unemployment, claims, and wages all independently correct that year, not one flagship release carrying the dimension); no single inflation sub-family explains that dimension's own weak/contrary role; growth's own directional consistency likewise reflects a mix, with retail specifically working against the pattern even as the dimension aligns overall. **State level vs. state change — a clean, striking result**: the LEVEL construction (already reported) works specifically in 2023-2024; the CHANGE construction is wrong-signed on BOTH labels in BOTH 2023 and 2024 — close to a mirror-image reversal in exactly the years that mattered — while leaning correct in the earlier, generally-wrong years (2019/2021). The predictive content in this construction comes from the state's own accumulated LEVEL, not a recent shift in it. **No new combined model proposed, per the owner's own binding instruction** — every genuinely new candidate this decomposition surfaces (a growth-only standalone test, a labor-only standalone test, a level-only-by-design construction) is recorded as a candidate for a FUTURE, separately and independently pre-registered test, not smuggled into this document's own reported result. Standing classification (MARGINAL general claim / PROMISING-EXPLORATORY for the 2022-2024 sub-period) is unchanged — this is diagnostic work, not a re-test. Full detail: `reports/historical_reconstruction/DIAGNOSTIC_DECOMPOSITION_RESULTS.md`. No existing hypothesis, evidence-ledger entry, macro-state-history row, or validation-ledger entry is altered by this revision. |
| 1.14 | 2026-09-19/20 | **The already-planned parameter-robustness sweep (v1.11's own §6 item #2), run immediately after the regime-conditioned test closed out inconclusively.** Pre-registered in full first (`reports/HISTORICAL_RECONSTRUCTION_ROBUSTNESS_SWEEP_PREREGISTRATION.md`) — a 3×3 grid (decay half-life {5,10,20} days × neutral-band threshold {0.15,0.25,0.40} SD) across all 5 already-examined years, both target measures, 20-day horizon (the only horizon this work has ever shown significance at). **A clean threshold-artifact-risk pass**: sign consistency stays in a stable 12-14/20 (60-70%) band across the entire grid, no cell collapsing toward chance or reversing direction — the originally-chosen parameters sit comfortably within this stable region, not an isolated peak. **Two further, disclosed findings genuinely sharpen the picture rather than merely confirming robustness**: (1) every correctly-signed, statistically significant cell across the entire 81-cell sweep is concentrated in ONLY 2023 and 2024 — 2022's own directional lean, noted in the original replication, never once reaches significance at any parameter combination tested; (2) at a longer decay half-life (20 days), 2019 becomes decisively, significantly WRONG-signed (5 cells, p=0.0007-0.049) — a materially stronger contradiction than the original setting showed, strengthening rather than weakening the case that 2019 is a genuine counter-regime, not noise. **Revised framing, disclosed openly**: this body of work supports "a real, parameter-robust, specifically 2023-2024-concentrated signal" more precisely than "beats a naive baseline generally across 2019-2024." Does not change the standing MARGINAL (general claim) / PROMISING-EXPLORATORY (2022-2024 sub-period) classification split from v1.12, but the PROMISING/EXPLORATORY sub-period is now understood to rest almost entirely on 2023-2024 specifically. Full detail: `reports/historical_reconstruction/ROBUSTNESS_SWEEP_RESULTS.md`. No existing hypothesis, evidence-ledger entry, macro-state-history row, or validation-ledger entry is altered by this revision. |
| 1.13 | 2026-09-19 | **Continuation of the v1.12 replication finding's own disclosed next step: a pre-registered regime-conditioned test on genuinely fresh years (2015-2018), never used to notice the original 2019-2024 split.** Pre-registered in full first (`reports/HISTORICAL_RECONSTRUCTION_REGIME_CONDITIONED_PREREGISTRATION.md`) with an explicit, falsifiable prediction stated before any result was seen. **Two real, disclosed data-acquisition/data-boundary limitations surfaced and were handled honestly, not worked around**: (1) the 2015-2018 EUR/USD+GBP/USD+USD/JPY price-data download proved intractable within this session (Dukascopy server-side rate-limiting; observed pace implied many hours to complete) — the test was openly scoped down to DXY-only (already one of the two pre-registered target measures) via a dated pre-registration addendum, not silently substituted; (2) the mechanical, causal Fed-funds-rate regime classification could only be computed for 2 of the 4 candidate years (2017, 2018 — both `hiking_regime`) since the calendar's own data begins exactly 2015-01-01, leaving no 12-months-prior baseline for 2015 or 2016 — correctly returned `insufficient_data` rather than guessed. **Result: the regime-dependence hypothesis disclosed at v1.12 is NOT confirmed by this out-of-sample test.** Within the two classified hiking-regime years, 2017 leans supporting (near-miss) but 2018 directly contradicts (sign-flipped); 2015 and 2016, though unclassifiable, point in opposite directions from each other under an informal real-world characterization. Reported honestly as a genuine negative-to-inconclusive result, exactly as valuable as a clean confirmation would have been — does not strengthen or weaken the v1.12 MARGINAL / 2022-2024-PROMISING-EXPLORATORY classification split, which tests a different, broader claim than this narrower regime test. Full detail: `reports/historical_reconstruction/REGIME_CONDITIONED_FRESH_YEARS_RESULTS.md`. No existing hypothesis, evidence-ledger entry, macro-state-history row, or validation-ledger entry is altered by this revision. |
| 1.12 | 2026-09-19 | **Owner-directed continuation of the v1.11 historical-reconstruction pilot: year-by-year replication (2019, 2021, 2022, 2024), the single most informative next step v1.11 itself named.** Same frozen methodology, parameterized only by year, via a new script (`scripts/historical_reconstruction_replication_by_year.py`) that duplicates the original's own logic exactly rather than modifying the frozen v1 script. **A genuine, disclosed sobering finding, not a clean confirmation**: cross-year sign consistency across 30 replication cells is above a coin-flip baseline (23/30 and 26/30) but well short of the pilot's own 12/12. Isolating the pilot's own only-significant horizon (20 days) reveals a sharper, more informative pattern than the aggregate number alone: 2019 and 2021 are BOTH cleanly sign-flipped (wrong direction on every cell, both target measures), while 2022, 2023, and 2024 form a clean, consecutive, same-direction run (correct on every cell, decisively significant in the two most recent years) — a genuine three-year-vs-two-year chronological split, not the single-lucky-year pattern this program has repeatedly caught elsewhere, and the split boundary lines up with a real, identifiable macro-regime shift (the Fed's own low/falling-rate era vs. its hiking-cycle-and-aftermath era). **A genuine regime-dependence hypothesis is disclosed, explicitly NOT tested in this same pass** — testing it now, having already seen which years split which way, would be exactly the post-hoc rescue this program's own standing discipline (§0.7) exists to prevent; it is recorded as a candidate for a future, independently pre-registered regime-conditioned test on genuinely fresh years. **Revised classification, a real downgrade disclosed openly, not smoothed over**: the general, year-independent claim from v1.11 is downgraded from PROMISING/EXPLORATORY to MARGINAL (real, above-chance evidence, not reliable across arbitrary historical periods); the specific 2022-2024 sub-period remains PROMISING/EXPLORATORY on its own, narrower terms, pending its own future regime-conditioned validation — never conflated with the broader claim. Full detail: `reports/historical_reconstruction/USD_2023_RECONSTRUCTION_RESULTS.md` §7, `reports/RESEARCH_LEDGER.md`'s own `HRECON-USD-2023` addendum. No existing hypothesis, evidence-ledger entry, macro-state-history row, or validation-ledger entry is altered by this revision. |
| 1.11 | 2026-09-19 | **Owner-directed: "I think we should go path b"** — after being asked directly to pick between the two honest paths §0.6.43 disclosed toward testing the program's own main research question, the owner chose path (b), the full-fidelity historical reconstruction specified at §0.6.42. **This program's first genuine attempt at the main research question itself, not a component test**: a scoped v1 pilot, pre-registered in full before any result was seen (`reports/HISTORICAL_RECONSTRUCTION_USD_2023_PREREGISTRATION.md`), USD-only and calendar-year-2023-only, chosen and disclosed for a concrete reason — a direct data-asset check found USD is the *only* currency with a rich, structured historical economic calendar (2015-2024, genuine actual/forecast values, not hindsight-reconstructed), making §0.6.42's own anti-hindsight requirement tractable to satisfy rigorously; the other 7 currencies have no comparable structured asset and would depend almost entirely on web search for historical dated evidence, exactly the failure mode §0.6.42 itself warns is hardest for the past. **Result** (`reports/historical_reconstruction/USD_2023_RECONSTRUCTION_RESULTS.md`, logged in `RESEARCH_LEDGER.md` as `HRECON-USD-2023`): a genuinely causal, mechanically-reconstructed day-by-day USD state (growth+inflation+labor dimensions; policy_expectation scored ZERO evidence, a disclosed real data-source limitation — every 2023 Fed Interest Rate Decision row has `actual == forecast` exactly, carrying no variance to standardize a surprise against) showed full 12-of-12 sign consistency against a naive baseline across two independent target measures (DXY, a sign-adjusted EUR/USD+GBP/USD+USD/JPY combination) and three horizons, with the 20-day `weakening` label independently clearing statistical significance on both target measures (p=0.046, p=0.032). Classified PROMISING/EXPLORATORY — a single-year, non-replicated pilot, explicitly not yet SUPPORTED; year-by-year replication (2019/2021/2022/2024, all within existing data coverage) is the single most informative next step, not yet started. **This does not resolve §0.6.43's own "not yet tested" disclosure outright** — one year of one currency is a proof that the reconstruction mechanics work end-to-end and a first real signal, not a completed answer to the main research question, which remains open pending replication and eventual multi-currency extension. No existing hypothesis, evidence-ledger entry, macro-state-history row, or validation-ledger entry is altered by this revision. |
| 1.10 | 2026-09-19 | **Owner-directed clarification, given in full after being asked directly how the price-impact-phase work (FX_H39-44) was actually going.** One new subsection added, §0.6.43, plus a forward cross-reference at §0.6.1 — extending, not replacing, the existing §0.6 discipline, which already specified nearly all of this (§0.6.1/§0.6.2/§0.6.18/§0.6.19/§0.6.34-38/§0.6.41 between them already cover the evidence-ledger → evolving-state → relative-strength → pair-watchlist → future-technical-layer pipeline and the "a quiet news day is not a quiet research day" principle). **What §0.6.43 adds is not a new architecture — it is an explicit statement of the main research question in the owner's own current phrasing** (*"whether this continuously updated macro-information framework can reliably identify meaningful relative currency strength and weakness before or while those relationships become visible in price, and whether that information provides a useful directional filter for a separate technical entry system"*), stated as the primary formulation going forward (§0.6.1's own narrower, release-centric framing is preserved, not deleted, and remains a valid sub-question), **plus one genuinely new boundary**: event-level surprise-vs-price tests (FX_H27/28/38's own COT-vs-price work, FX_H29's DXY work, FX_H30's VIX-regime conditioning, FX_H39-42's COT/DXY conditioning of technical patterns, and FX_H44's NFP-surprise-vs-price test, run the day before this revision) are explicitly named as legitimate **component research**, never a test of, nor a substitute for, the main research question — a NULL result on a single release type says nothing about whether the accumulated multi-dimensional state itself has value, since the two are different questions tested with different constructions. **A disclosed self-correction, not a retraction**: FX_H44's own pre-registration in `reports/RESEARCH_LEDGER.md` described itself as testing "the actual thing" this program's price-impact phase should be testing — an overstatement, corrected here; FX_H44's own result stands exactly as reported, only its own interpretation is sharpened. **The honest state of the main research question disclosed directly**: not yet tested, because the live daily-tracking framework (`reports/macro_program/`) has only ~1 week of accumulated history, far too short for §0.6.20/§0.6.21's own naive-baseline comparison to be trustworthy — two paths named, neither yet started: (a) let the live framework keep accumulating real history over weeks/months; (b) the full-fidelity historical reconstruction already specified at §0.6.42. No existing hypothesis, evidence-ledger entry, macro-state-history row, or validation-ledger entry is altered by this revision — every prior entry, including FX_H44's own result, stands exactly as logged; this revision sharpens how that result (and any future component-test result) is understood, never what it says. Framework-only revision — no hypothesis tested, no result altered, no variant budget consumed. |
| **2.0** | **Owner-directed 2026-09-26 (pasted 21-section directive): FX Macro & Fundamental program REACTIVATED and moved to the FRONT of the research sequence; architecture set to ECONOMIC THEORY → FUNDAMENTAL STATE → RELATIVE CURRENCY STATE → PRICE/REGIME → TECHNICAL EXECUTION → COST/VALIDATION.** Header/status rewritten; new governing §0.8 supersedes §0.7.7 (quant-primary) and un-pauses §0.6; eight-currency universe mandatory. Deliverables: `reports/macro_fundamental/FX_MACRO_MODEL_MAP.md` (17 models; grounded in Meese-Rogoff, Rossi 2013, Engel 2016, BIS WP 590/592), `reports/macro_fundamental/FX_FUNDAMENTAL_STATE_SPEC.md` (8 currencies x 14 dimensions, PIT rules, relative layer, data map). FX_H45-H53, FX_H52 (kept as price/regime magnitude component), cost-rejected findings, nulls, validation framework and ledger all remain valid; nothing altered. Full v1.20 archived verbatim at `reports/archive/RULES_v1_20_QUANT_PRIMARY_ARCHIVE.md`. Framework-only revision — no hypothesis tested, no variant budget consumed. |
| **2.1** | **Macro/fundamental Phase 1 historical pass (2026-09-26): 11 pre-registered screens (MACRO-1..11), all dev 2015-20 / val 2021-25 / fresh 2025-07..2026-09 where data allow, primary-source data (BIS policy rates and REER via stats.bis.org SDMX, ECB fixings, OECD MEI, owned WTI/copper/VIX).** Policy level/direction, yield direction/slope, carry x VIX, inflation, labour, PPP and BIS-REER valuation, commodity terms-of-trade, divergence-to-volatility: all NULL/sign-unstable (valuation reverted 2015-20 and continued 2021-26; commodity moves are priced contemporaneously). The commodity and rate 'state-vs-price gap' looked MARGINAL (36/36 neighbourhood cells positive) but the mandatory naive-baseline check (MACRO-9) showed it is plain 63-day currency reversal with no incremental fundamental value; reversal itself fades then flips out of sample. Synthesis: `reports/macro_fundamental/MACRO_PHASE1_SYNTHESIS.md`; per-screen reports `MACRO1..8_*_RESULTS.md`; ledger rows in `reports/RESEARCH_LEDGER.md`. No hypothesis SUPPORTED; no variant budget consumed. New standing rules: every fundamental state must beat a naive reversal/vol-persistence baseline; data acquired: `data/macro_fundamental/` (BIS policy rates, REER, ECB fixings, OECD rates/CPI/unemployment); FRED timed out this session, DBnomics and stats.bis.org work. Next: expectation/surprise data (consensus, OIS paths), pre-registered regime-conditional test only if independently motivated. |
| **2.2** | **Expectation-dimension pass (2026-09-26): daily 2y yields from primary sources for USD/EUR/GBP/JPY/CAD/CHF (UST, BoC, ECB, BoE, MoF Japan, SNB; RBA blocked, NZD unavailable) -> MACRO-12/13.** Rate-expectation shifts are priced concurrently (corr +0.30) with no forward lead (NULL). A large-differential carry rule (|2y diff| >= 2.5pp, long higher yielder, 60d) was positive in dev/val/oos and beat a momentum baseline, but is JPY-dominated, its primary 1.5pp threshold failed in dev, and the frozen rule FAILED on the held-out currency CHF (spot -0.95%, total incl. carry -0.23%) -> NULL as a general rule. New standing rules: carry income reported separately from spot; any carry/level rule must be tested on a held-out currency before it is believed. Detail: `reports/macro_fundamental/MACRO12_13_2Y_EXPECTATION_AND_CARRY_RESULTS.md`. No variant budget consumed. |
| **2.3** | **AUD data and factor-era baseline (2026-09-26):** RBA 2y yield added (DBnomics RBA/F2); the frozen large-differential carry rule fails a second held-out currency (AUD: spot -0.14%) -> NULL confirmed; classic FX factors (carry, 12-1 momentum, REER value) tested across four eras 2000-2026: none significant in any era, carry/momentum best pre-2008 and faded, value flipped negative in 2021-26 -- the wider record behind the program's nulls. First consensus data located: RBA market economists' forecasts (cash rate, inflation, GDP, unemployment; quarterly, 2001-2026) via DBnomics, not yet used. Detail `reports/macro_fundamental/MACRO14_15_AUD_HOLDOUT_AND_CLASSIC_FACTORS.md`. No variant budget consumed. |
| **2.4** | **Macro-first Phase 1 closing assessment (2026-09-26): 16 pre-registered screens on free primary-source data; MACRO-16 (VIX-change risk state vs haven-minus-risk basket) NULL, same-window corr +0.40, no lead.** Across policy, yields, inflation, labour, valuation, commodities, rate expectations and risk, information is priced contemporaneously (corr +0.2 to +0.6) with no forward lead; apparent leads fell to price reversal (fades then flips), a yen-only regime (fails held-out CHF and AUD), or era effects (classic factors). Well-documented negative; boundary = data not available free (consensus surprise, OIS paths, flows, options). Refresh/monitor script `scripts/macro_refresh_and_retest.py`. Owner decision needed on direction: (1) monitor only, (2) acquire consensus/OIS data, (3) return to the price/volatility layer (FX_H52) or another instrument. No variant budget consumed. |
| **2.5** | **Two dynamic angles (2026-09-26): MACRO-17 consensus-free surprise (market's own 5-min reaction to 318 US NFP/CPI/FOMC events, 3 pairs, real spreads): NULL; MACRO-18 income-inclusive carry premium: net positive in all four eras 2000-2026 (+0.72/+0.18/+0.19/+0.21%/m), all-sample SR 0.40 (vol-scaled 0.45), but significant only pre-2008 and with negative skew (max DD -52% unscaled) -> MARGINAL, a structural risk premium, not predictive alpha.** Detail `reports/macro_fundamental/MACRO17_18_RELEASE_REACTION_AND_CARRY_PREMIUM.md`. No variant budget consumed. |
| **2.6** | **MACRO-19 (2026-09-26): pre-registered VIX crash filter for the carry premium REJECTED** (prior-level VIX cannot anticipate crash onset: worst month unchanged at -20.4%, SR 0.40 -> 0.26; only trailing realised-vol scaling controls drawdown, -52% -> -20%). Carry premium post-2010 SR 0.34, t 1.4: real in aggregate, not distinguishable from zero since 2008. Charter note: the premium is larger in wider (G10+EM) universes, outside the current 'major FX only' scope; owner decision. No variant budget consumed. |
| **2.7** | **MACRO-20/21 (2026-09-26): flow-calendar effects (month-end hedge rebalancing, London 4pm fix) NULL (sign flips / negative after spread); US-policy-regime explanation of the era flips NULL under a pre-registered episode-replication rule (value works in easing, fails in tightening but t -1.6; carry and momentum unaffected; net carry income positive in all 9 episodes).** Program now 21 screens; conclusion unchanged. Detail `reports/macro_fundamental/MACRO20_21_FLOW_CALENDAR_AND_FED_REGIME.md`. No variant budget consumed. |
| **2.8** | **MACRO-22 (2026-09-26): three pre-registered carry-construction variants (carry/vol ranking, rank-weighted all-8, vol-targeted rank-weighted) do NOT improve the simple top-2/bottom-2 policy-rate carry; best construction remains simple + trailing-vol scaling (SR 0.45, post-2010 0.34, maxDD -20%).** Practical spec with honest expectations (~+2.5%/yr at 5% vol all-sample, ~+1.8%/yr post-2010, not statistically distinguishable from zero since 2008, negative skew) written as an owner decision, not an edge claim. 22 screens in total. No variant budget consumed. |
| **2.9** | **MACRO-23/24/25 (2026-09-26): priced policy path (2y - policy, relative) wrong-signed 2015-26; its reversed-sign hypothesis, registered afterwards, fails on fresh 2005-14 data (original sign worked then) and on held-out CHF -> era-dependent sign, NULL both ways; frozen large-differential carry rule fails a fresh decade too (spot -0.52%, worst -27%).** Long primary-source 2y yield history (1999-2026) now on disk (`data/macro_fundamental/yields_2y_daily_long.csv`). Cross-cutting conclusion: the sign of nearly every fundamental relation changes across eras 2005-14 / 2015-20 / 2021-26. 25 screens. No variant budget consumed. |
| **3.0** | **MACRO-26 (2026-09-26): adaptive walk-forward factor allocation (follow each classic FX factor's trailing 12/24/36-month performance, ON/OFF and SIGN) is worse than static in every era and lookback (all-sample SR -0.04 to -0.37 vs static 3-factor +0.25, static carry +0.34).** The 'sign flips across eras' explanation of the program's nulls is descriptive, not exploitable: the flips behave like noise around a near-zero mean. Only mildly positive, low-drawdown object found: a static equal-weight sleeve of carry (with income), momentum, value (SR 0.25, max DD -8.6%, not significant). 26 screens; macro-first Phase 1 considered complete. No variant budget consumed. |
| **3.1** | **Charter widened by the owner (2026-09-26, AskUserQuestion): FX universe extended from the 7 majors to G10 + EM (25 currencies; exclusions fixed ex ante: hard pegs DKK/HKD/BGN, ISK, CNY, SGD).** New primary data on disk (`data/macro_fundamental/wide/`: ECB fixings for 25 currencies, BIS policy rates, BIS broad REER). MACRO-27/28/29: the wide carry premium is not larger net of assumed EM costs (ALL SR 0.23, post-2010 0.03; G10-only best 0.37; EM-only post-2010 negative); its sign and size hinge on the EM swap markup (0 -> SR 0.40 post-2010, pre-registered 1.5%/yr -> 0.03, 3%/yr -> negative); wide static 3-factor SR -0.20; MACRO-29 (REER momentum, registered after seeing wide VALUE) fails all subset checks and is ~0 gross. Needed to settle: broker's actual EM swap/financing rates and spreads. Detail `reports/macro_fundamental/MACRO27_29_WIDE_UNIVERSE.md`. 29 screens. No variant budget consumed. |
| **3.2** | **MACRO-30 + final consolidated report (2026-09-26):** carry breakeven swap markup measured -- G10-only tercile carry stays positive at every markup tested (post-2010 +0.05 to +0.12%/m, SR 0.18-0.39; turnover cost negligible), ALL-25 breaks even at ~1.5%/yr EM markup. `reports/macro_fundamental/FX_MACRO_PROGRAM_FINAL_REPORT.md` consolidates 30 screens, data assets, results by dimension, the only positive structure (interest-income carry premium, ~0.8-1.4%/yr G10, an owner Stage-3 decision), standing lessons and the boundary (needs broker swap tables, consensus/OIS data). No variant budget consumed. |
| **3.3** | **Carry-premium decision engine (2026-09-26, Stage 2 engineering, not an edge claim):** `engine/carry_portfolio.py` (pure functions: G10 tercile weights by prior-month-end policy rate, trailing-vol scaling, expected income), `scripts/carry_current_signal.py`, `tests/test_carry_portfolio.py` (3 pass). Current target (BIS data to 2026-09-22): long AUD, NOK, USD; short SEK, JPY, CHF; expected interest income ~1.6%/yr on gross-1 notional before swap markups/spreads. No live feed, swap, or spread data; owner Stage-3 decision. No variant budget consumed. |
| **3.4** | **MACRO-31 (2026-09-26): drift after 1,800 central-bank policy-rate changes across 25 currencies (1999-2026, de-clustered, forward window from the next fixing): NULL** (h5 +0.08% p .07, hit 51%; by era +0.08/+0.14/+0.17/-0.01%; turning points not stronger; cuts continue +0.27% at h20, hikes give back -0.12%). 31 screens. No variant budget consumed. |
| **3.5** | **MACRO-32 (2026-09-26): time-series momentum (12-1 sign, vol-scaled to 10% risk, monthly, costs) in the wide universe: NULL** (SR 2001-07 0.48, post-2010 -0.02, all-sample 0.11; G10/EM/ALL alike); reproduces the documented pre-2008 trend premium and its decay. 32 screens. No variant budget consumed. |
