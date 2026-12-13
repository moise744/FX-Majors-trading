# FX Fundamental-to-Technical Research Framework

**Version:** 5.0 (2026-11-09): §23 EURUSD + USDJPY focus program added on the owner's direction; built on the 4.0 rewrite (2026-10-07), which replaced v3.5.
- **Owner:** Moise.
- **Status:** the single authoritative rule set for any AI working in this repository. Where this file and anything older disagree, this file wins.
- **Previous specifications are archived verbatim and remain research of record:**
  - `reports/archive/RULES_v3_5_MACRO_FIRST_FINAL_BEFORE_V4_REBUILD_ARCHIVE.md` (v3.5, macro-first program);
  - `reports/archive/RULES_v1_20_QUANT_PRIMARY_ARCHIVE.md` (v1.20, quantitative program).
- The sibling MNQ program (`../MNQ-Futures-trading/`) is **paused** by owner decision (2026-10-07; resumed 2026-10-11 to 2026-11-08; paused again 2026-11-09 when research moved to EURUSD + USDJPY, §23); its results stay valid there.

> **The question.** Can information that becomes available *before and during* the formation of official economic numbers tell us which currencies are strengthening or weakening, why market participants would need to buy or sell them, and which pair deserves attention today? And can a technical entry turn that view into a realistic, cost-surviving trade (minutes to a few days) for a small account?
>
> **Fundamentals choose the direction, the currencies and the reason. Technical analysis chooses only the entry.**
>
> **We are not trying to predict the official monthly report.** We are testing whether earlier, point-in-time information contains useful information about future FX price behaviour, and whether that can become a realistic trading process.
>
> **The research discovers the strategy; we do not decide it in advance.** Every idea in this file is a hypothesis to test, including the framework's own structure. "No edge exists in this chain" is as acceptable a finding as "an edge exists".

---

## 0. Precedence

| Tier | Covers | Rule |
|---|---|---|
| **1 Integrity** | Point-in-time availability, no lookahead, no hindsight, data quality, reproducibility, owner data instructions | Always wins |
| **2 Discovery** | Information sources, economic chains, currency state, participation, technical entries | Free inside Tier 1 |
| **3 Validation** | Pre-registration, chronological testing, held-out and sealed data | Beats any promising result |
| **4 Strategy engineering** | Entry, stop, exit, execution, costs, sizing | Only after Tier 3 |
| **5 Deployment** | Small-account risk, paper trading, live decision | Only after Tier 4; owner decides |

Conflict rules:
- Discovery vs point-in-time: **point-in-time wins**.
- Profit vs realistic execution: **execution wins**.
- A promising result vs held-out validation: **validation wins**.

**Neutrality:** standards are never relaxed because results are negative or tightened because they are positive. Definitions, periods and pass criteria never change after results are seen.

---

## 1. Mission

Determine whether the following chain is real, link by link:

**Raw incoming information → economic meaning → currency fundamental state → relative strength/weakness → reason for participation → pair selection → technical entry → risk-managed trade → measurable, repeatable edge after costs.**

- **If the chain works,** build it into the daily trading framework (§8).
- **If one link fails,** identify exactly where the chain breaks and why.
- **If the whole chain fails,** say so plainly.

Do not assume FX suits the account size or the approach. The research decides.

**Final conclusions are always reported separately and plainly:**
- **A.** No useful relationship between timely fundamental information and FX movement (in the information tested).
- **B.** Information predicts FX, but only at horizons the account cannot hold (multi-week, or too much margin or gap risk).
- **C.** A real relationship exists at a holdable horizon (minutes to a few days), but cannot be traded profitably after costs, swaps and gaps (or not at small-account size).
- **D.** A real, tradable, cost-surviving process (minutes to a few days) exists for a small account.
- **E.** Several independent parts of the chain each add value and combine.

Also report which link of the chain is the binding constraint.

---

## 2. What we already know (prior evidence; clues, not conclusions)

Earlier programs in this repository and its sibling tested much of this territory. The results are research of record and **inform priorities**. They are not proof that the new framework fails, because its constructions are new: raw and early information, currency state, participation, technical entry.

| Prior finding (source) | What it means for v4 |
|---|---|
| 32 pre-registered macro screens (policy, 2y yields, inflation, labour, valuation, commodities, risk, flows, release reactions) were **null for forward FX direction**; the information was priced the same day (`reports/macro_fundamental/FX_MACRO_PROGRAM_FINAL_REPORT.md`) | Slow, monthly or official-statistic states are a weak starting point. Test **faster, earlier, rawer** information and **intraday** horizons, and always beat a naive baseline |
| The FX Macro Nowcasting program found early public information was obtainable ahead of releases (9+ sources, 7 currencies), but **earliness did not translate into FX price impact** | Earliness alone is not enough. The test must show that the information was **not already priced** when it became public, and that it moved price after it arrived |
| The USD day-by-day information-state reconstruction 2015-2024 was MARGINAL: a real but **2023-24-concentrated**, regime-dependent signal (`reports/historical_reconstruction/`) | A currency-state approach can show something. Regime dependence and era concentration are the main risks; replication across years is mandatory |
| The only cost-surviving structure was a small **carry (interest-income) premium**: G10, monthly, about 1%/yr; not a forecast | Carry is multi-week and too small for a $100-500 account to be the strategy. But since holds past rollover are now allowed, **the swap sign matters**: a hold in the positive-carry direction earns it, against it pays it. Report it per trade |
| Many quantitative FX price patterns (FX_H1-H53) were null or cost-rejected; spreads decide small edges | The technical layer must beat **random entries on the same days and direction** (the placebo test). Costs are measured, not assumed small |
| MNQ program: patterns found in 2020-25 repeatedly **failed in 2012-19**; published effects faded after publication; release information was priced **within one minute** | Use an **independent-era check** (§13) and the staleness gate. Expect release reactions to be fast |

---

## 3. Scope and universe

- **Currencies (none silently dropped):** USD, EUR, GBP, JPY, CHF, CAD, AUD, NZD.
- **Pairs:** the 7 USD majors (EURUSD, GBPUSD, USDJPY, USDCHF, USDCAD, AUDUSD, NZDUSD) plus the crosses formed from the 8 currencies. Crosses may be synthesised from USD legs for research; their **costs are always the real cross spread**, never the sum of two USD-pair spreads assumed tight.
- **Each currency has its own information structure.** What matters for AUD (China, commodities, RBA) differs from JPY (yields, risk aversion, MoF) or CHF (haven flows, SNB). Never assume one template fits all.
- **Holding period: discovered, not imposed (owner, 2026-10-07).** FX trades continuously from Sunday 17:00 to Friday 17:00 New York time, so there is no daily close-and-reopen gap. Positions may be held from minutes up to a few days inside the trading week if that is where the effect lives. Holding past the daily rollover is allowed, but it is never free:
  - **Rollover (17:00 New York daily):** the swap (interest-rate difference, paid or earned; triple on the roll into Saturday, usually Wednesday→Thursday) and the 3-10x wider spread at rollover are charged in every test (§16). Entries and exits are never placed in the rollover window.
  - **Weekend gaps:** Friday close → Sunday open is a real price gap that can jump a stop. **Default: flat before the Friday close.** Holding over a weekend is allowed only if the research measures the gap risk for that strategy and it is affordable at small-account size (§15).
  - **Margin:** longer holds tie up margin; position count and size respect the small-account limits (§15).
  - **Practical fit:** the owner trades from Kigali; holds and checks must fit realistic attention, and automation needs are stated.
- **Intraday first, then longer:** short holds are studied first (most of the daily process is built around them), but a valid effect at 1-5 days is **in scope**, not objective-incompatible. Only effects needing multi-week holds, or holds the account cannot carry, are **OBJECTIVE-INCOMPATIBLE**, documented separately and never called "no edge".
- **Historical research starts in 2020** (owner instruction) and proceeds **forward in time**. Pre-2020 data is used only as an independent era for confirmation (§13), never for discovery.
- **Other instruments:** none, unless the owner directs. MNQ is paused.

---

## 4. Integrity rules (Tier 1)

1. **Point-in-time, always.** A value may inform a decision at time t only if its **first-known timestamp ≤ t** (§5). No exceptions.
2. **No lookahead at any level:**
   - feature (future observations);
   - dataset (built with later knowledge);
   - revision (a revised value used where the first print was different);
   - selection (choosing a rule after seeing its validation result);
   - research process (letting held-out data steer discovery);
   - execution (fills that could not have happened).
3. **No hindsight narratives.** "This news happened, then EURUSD went up" is not evidence. Only "the information available at T would have produced this decision **before** the move" counts (§12).
4. **No cherry-picking** of news, currencies, pairs, periods, or days. No removal of bad periods.
5. **Freeze discipline.** A rule is fixed before its test. Any change makes a new candidate with a new ID.
6. **Honest labels.**
   - Discovery results are **exploratory**; their p-values are descriptive.
   - Inspected data is never called unseen.
   - Profitability is judged on **net** results of the **frozen** rule.
7. **No invention.** Never invent data, historical availability, publication times or results. If a time cannot be established, the item cannot be used historically.
8. **Risk ethics.** No martingale, no averaging down, no size increase after losses, no excessive leverage because the account is small.
9. **Reproducibility.** Every result records its data, code path, version and sample designation (§20).
10. **Owner data instructions** (Tier 1 until the owner changes them):
    - **Yahoo data is never used as evidence.**
    - **No data purchases** (owner, 2026-10-02): owned and free sources only. If free data cannot answer a question, record the limitation instead of approximating silently.
    - The owner's email is never sent to outside services without permission (e.g. SEC EDGAR's required contact header).

**Named-bias checklist**, run on every result before trusting it:
- curve-fitting; data leakage; lookahead; hindsight; survivorship;
- confirmation bias (hypothesis and falsification fixed first);
- **methodology-availability hindsight** (was the method usable then?);
- **threshold artifacts** (does the result survive nearby thresholds?);
- **unnecessary complexity** (prefer the simpler construction);
- **the staleness gate:** a famous, easily read public pattern is presumed priced until it survives honest net testing.

---

## 5. Point-in-time information discipline

**Rule:** for every input, record and respect:
1. when it was **actually published** (actual time, not scheduled; time zone stated);
2. **exactly what value** was available at that time (the first print, not today's revised value);
3. whether and when it was **revised**, each revision with its own timestamp;
4. whether it arrived **before or after** the price move being studied;
5. whether a trader could **realistically have consumed it** in time (access, cost, latency).

**Information state.** The research reconstructs, for any moment t, the set of all items with first-known time ≤ t, accumulated in order.
- A final release enters the state only at its actual release time; revisions only at theirs.
- Nothing is back-filled. A final number is never treated as known earlier.
- Code: a tested `information_state(items, t)` helper; port the tested version from `../MNQ-Futures-trading/engine/pit.py` and keep its tests.

**Source timing rules (defaults; verify per source):**

| Source type | First-known time |
|---|---|
| Scheduled economic release | Actual release time (e.g. 08:30 ET US, 07:00/10:00 CET Europe, 07:00 UK, 08:50 JST Japan, 11:30 AEST Australia) |
| Daily market series (yields, VIX, fixings) | After the series' own close or publication time; used from the next decision |
| Weekly data (e.g. US jobless claims) | Release time (Thursday 08:30 ET for claims) |
| CFTC COT | Friday 15:30 ET for the prior Tuesday's positions; holiday weeks later. Never keyed to the "as of" date |
| Nowcasts (GDPNow, NY Fed, Cleveland Fed) | Their publication time, from archived vintages only |
| Central-bank statements, minutes, speeches | Actual publication or delivery time |
| News items | Publication time of the item as it existed then; never a later rewritten label |
| Revised series (most macro) | First-print vintage only (e.g. ALFRED); never today's database value |

Every source's timing facts go in `reports/ledgers/INFORMATION_AVAILABILITY_LEDGER.md`. **Automated PIT tests** check that no item is used before its first-known time.

---

## 6. Raw-data-first philosophy

- **Prefer raw or underlying data over finished indicators.** Build our own measures from the components rather than reading a headline or a third-party score.
- **The goal is not to beat the official report's accuracy.** It is to find out whether earlier information carries market-relevant content **before** the official number arrives.
- **Every candidate source answers these questions** (recorded in the Source Registry, §10):
  1. What does it measure?
  2. When is it published?
  3. What underlying activity does it represent?
  4. Is it raw or processed?
  5. Is it revised?
  6. How quickly is it available, and to whom?
  7. What exactly did a trader know at the time?
  8. Does it contain information not already known?
  9. Does it historically affect FX, which currencies, for how long?
  10. Is the effect tradable after costs?
- **COT example (the general problem).** Positioning data arrives three days late. Test objectively whether COT adds anything at the horizons we trade, and whether any free earlier positioning proxy exists (e.g. exchange daily open interest or volume, broker sentiment). Do not assume either way. Prior result: COT positioning as a state was null in earlier FX and MNQ work.

---

## 7. The economic chain: from information to currency demand

**Information alone does not create a trade.** For every information category, investigate the full chain and record where it holds or breaks:

1. **Information:** what happened? How early, how surprising (vs a point-in-time expectation)?
2. **Economic meaning:** what does it say about growth, inflation, employment, consumption, trade, housing, credit?
3. **Expectations:** does it change interest-rate or policy expectations? (Measured by market-priced variables where available: 2-year yields, rate differentials.)
4. **Participants:** who would care? Why would they act (rebalancing, hedging, rate-differential capital flows, risk reduction)?
5. **Currency implication:** why would that action require buying or selling this currency, **relative to which other currency**?
6. **Price response:** did FX actually respond? How fast? Did it persist, or reverse?
7. **Tradability:** was the response large enough and late enough to capture after costs?

**"Good news → currency up" is a hypothesis to test, not a rule.** Its sign and size can depend on the policy regime, risk environment and what was already priced (the prior USD reconstruction found regime dependence).

Record each tested chain in `reports/ledgers/CHAIN_LEDGER.md`: category, currency, each link's evidence, and the verdict at each link.

---

## 8. The daily framework (target product, to be validated)

The end product, **if the evidence supports it**, is a process the owner can follow every day. Each step below is a component to build **and test**; any step that fails testing is removed or replaced.

**Before the session**
1. **New information:** what arrived since the last session (from the validated information set, §10)?
2. **Meaning:** what does it say about the underlying economy (the §7 chain), not just the headline?
3. **Currency state:** update each of the 8 currencies (§9).
4. **Relative view:** which currencies look strongest and weakest, and which pairs express that divergence?
5. **Catalysts:** is anything scheduled or developing today that could make larger participants active (§11)?
6. **Watchlist:** which pairs deserve attention today, and why, written down **before** any entry.

**During the session**
7. Monitor new information, update the state, and check whether the thesis is strengthening or weakening.
8. Enter **only** when the pre-defined technical setup (§14) occurs on a watchlisted pair in the thesis direction.
9. Apply the pre-defined risk rules (§15).

**After the trade**
10. Record the information, state, setup, execution and outcome in the trade journal (`reports/ledgers/TRADE_JOURNAL.csv`). This becomes forward data (§13).

**Information hierarchy deliverable.** The research must produce, from evidence, a short ranked list:
- "check these categories first";
- "if something changed here, check these";
- "these sources are redundant, too late, or historically useless".

Its exact contents are **discovered**, not assumed.

### 8.1 Pre-release anticipation positioning (owner, 2026-10-08)

This is the owner's core idea:
1. Accumulate raw and early information **before** a scheduled release.
2. Form an expected direction from it.
3. **Enter before the release**, and let the release move price in the anticipated direction.
4. Control the downside with a pre-defined stop.

It is a first-class hypothesis, tested with these rules:
- **The anticipation is built only from the information state at entry time** (§5): nowcasts, earlier-released components, weekly data, surveys, each at its first-known time. Nothing published after entry.
- **The real question is whether our accumulated view beats the market's own expectation.** Price reacts to the surprise relative to what traders already expected (consensus, which is paid and not owned). If our information is public, it may already be priced. The test therefore measures whether our signal **predicts the direction of the release-time move**, not merely the released number.
- **Hit rate is the key diagnostic.** Report how often the anticipated direction matches the release-window move (e.g. 08:29 -> 08:35), per era. Chance is 50%.
- **A stop limits losses; it does not create an edge.** With a 50% hit rate, a stop produces many small losses plus costs. Stops are modelled realistically through news:
  - a stop breached during the release minutes fills at that minute's worst price (gap/slippage), not at the stop level;
  - spreads around releases are the measured wider ones.

  Results are reported with and without the stop.
- **Entry timing is pre-declared:** e.g. 30 minutes before the release, or at the prior day's close for an anticipation drift. Entries are never inside the release minute. Exits are pre-declared: a fixed time after the release, the stop, or the target.
- **Small-account sizing:** the stop distance must fit ≤1% risk at micro-lot size (§15); gap-through-stop losses count in the risk budget.
- **Validation as everywhere:** two-era discovery (2015-19 and 2020-23), then a one-shot test on 2024-25 or forward data.

---

## 9. Currency state representation

- The research investigates how best to represent the current fundamental condition of each currency. A **heatmap is one candidate, not a decision.**
- **Candidate dimensions,** each kept only if testing shows it adds value:
  - economic momentum from early or raw data;
  - surprise vs point-in-time expectations;
  - policy and rate expectations;
  - positioning;
  - risk environment;
  - commodity and terms of trade;
  - uncertainty or confidence.
- **Rules:**
  - Dimensions stay separate until a combination is tested (no premature single "score").
  - The state is computed **only** from the information state at t (§5).
  - Every representation is compared against **naive baselines**: recent price momentum, recent reversal, volatility persistence, carry, and "no information".
  - A state that only restates recent price movement adds nothing.
- **Relative state is what trades.** FX is always one currency against another. The test is whether the strong-minus-weak **pair** behaves differently from other pairs on the following session(s).
- Output target: a compact display the owner can read in a minute, showing direction, strength, what changed, and confidence for each currency.

---

## 10. Information-source discovery

- **Do not assume** any newsletter, website, calendar or indicator is useful. Map the information ecosystem per currency, then test.
- **Source Registry:** `reports/ledgers/SOURCE_REGISTRY.md`, one row per source, with the §6 ten questions answered and its test status.
- **Candidate categories to investigate:**
  - weekly and high-frequency activity (e.g. US claims, fiscal daily statements, mobility/travel counts);
  - flash and early surveys (PMIs where historical first prints are obtainable, regional Fed surveys);
  - official nowcasts and their vintages;
  - early components released before headline aggregates;
  - market-priced expectations (2-year yields, rate differentials);
  - central-bank communication;
  - positioning; and timestamped news.

  Each must pass the PIT check before use.
- **Free-data reality.** Many early or raw datasets are paid (card spending, full PMI history, consensus snapshots, intraday news feeds, option data). Under the no-purchase rule these are **DATA-LIMITED**: recorded as such, never approximated silently.
- **Reduce to a small set.** The goal is a short, evidence-based daily reading list, not hundreds of sources.

---

## 11. Participation: what makes traders act

**Central question: news gives information; what shows that participants will act on it?** For each information category and catalyst, test:
1. How unexpected was it (vs a PIT expectation)?
2. Did it change expectations (yields, rate differentials)?
3. Did participation rise: realised volatility, range expansion, tick volume, spread changes?
4. Was one currency affected more than another?
5. How quickly did price react (seconds, minutes, hours)?
6. Did the move persist into the session, or reverse?
7. Only in certain regimes?

**Expect speed.** Prior evidence: scheduled-release information is often priced within the first minute. Tradability depends on whether a **later, slower** component exists, e.g. a trend that continues for hours or days after the reaction, or a session where the information is acted on later (London or New York opening on overnight information).

---

## 12. Historical testing methodology

**Chronological reconstruction, without hindsight.** For each historical decision point T:

**information state at T → fundamental interpretation at T → currency state at T → pair selection at T → technical setup at T → entry → exit → outcome after costs.**

- Never: today's knowledge → explain yesterday's move.
- **Proceed forward in time** from 2020; never start from recent successful examples and work backward.
- **Rules are fixed before each test** (pre-registration file `reports/PREREG_<ID>.md` written before the data are joined).
- **Test link by link, then the whole chain:**
  1. information → FX response (per category, per currency);
  2. state → next-session relative performance;
  3. participation → follow-through;
  4. technical entry → improvement over random entry on the same pair, day and direction;
  5. the full chain → net trading result.

  A full-chain result is credible only if the links behind it hold.
- **Baselines, always:** no information, naive momentum, naive reversal, carry, volatility persistence, random entry. A candidate must beat the relevant baseline, not just zero.
- **Every result is reported per year** (2020, 2021, ...) with the halves, never only pooled. One good year out of six is roughly chance.

---

## 13. Validation methodology

**Three layers, never merged:**
- **Discovery:** finding relationships. Unlimited tests, all logged, p-values descriptive. Holm/BH within each declared family, for reporting.
- **Validation:** a frozen rule tested once on data its discovery did not use.
- **Final strategy:** only rules that pass validation, including falsification tests, may enter the live framework.

**Data designations:**

| Set | Period | Use |
|---|---|---|
| **Discovery** | 2020-01 to 2023-12 | Exploration, as the owner directed |
| **Validation (V1)** | 2024-01 to 2025-12 | One-shot per candidate family. **Disclosure:** earlier programs inspected these years with different constructions; label results "held out from this family, not untouched" |
| **Independent era (V2)** | 2015 to 2019 (owned 1-minute data; earlier if downloaded) | One shot per family. Tests whether an effect is a 2020s artifact |
| **Sealed fresh (V3)** | 2026-01 onward | Not downloaded or computed on during discovery. One shot |
| **Forward (V4)** | Live paper or demo trading from the start date | The gold standard; pre-specified sequential monitoring rule |

**Validation rules:**
- **One shot:** a frozen rule is tested once per set. A modified rule tested again on the same set is not validation.
- **Held-out currencies:** a rule discovered on some currencies or pairs is also tested on currencies it never saw, where meaningful.
- **Falsification tests stated at freeze:** where the effect should vanish (wrong timing, mirror direction, placebo event, wrong regime). A candidate that fails them is rejected even if its headline passes.
- **A discovery result that is weak, or opposite in sign, but passes validation** is treated as suspicious and needs replication.
- **Power:** before spending a one-shot set, estimate power. If too low, keep the set and wait for more data.

---

## 14. The technical-entry layer

- **Technical analysis is an execution mechanism, never the source of direction.** It answers "where and when to enter", only on a watchlisted pair, only in the thesis direction.
- **Entry templates are pre-declared** as a small family (e.g. pullback to a session level, breakout of the session's opening range, a reclaim of a prior-day level). They are not tuned after results.
- **Placebo test, mandatory:** each entry template must beat **random entries on the same pairs, days and direction, with the same exit**. Otherwise it adds nothing over simply being in the thesis direction. (MNQ lesson: high win rates were often bracket artifacts.)
- **Each strategy defines:** when the signal is known; when the order can be sent; latency; fill model; stop placement and when it becomes active; target or exit rule; time stop (maximum holding period stated in advance; flat before the Friday close unless weekend holding was justified, §3).
- **Stops and targets** come from the adverse- and favourable-excursion distributions of the discovery data, never from the profit-maximising parameter. A stop that works only at one exact value is suspect.
- **Trailing vs fixed exits** are compared head to head, never assumed.

---

## 15. Small-account constraints ($100-500)

- **Feasibility first.** A strategy that only works with size the account cannot carry is OBJECTIVE-INCOMPATIBLE.
- **Position sizing:**
  - Micro lot (0.01) on a USD-quoted pair is about **$0.10 per pip**; nano lots (0.001) where the broker allows.
  - Risk per trade **≤ 1% of equity** by default (e.g. $2 on a $200 account means a 20-pip stop at 0.01 lot).
  - The research reports whether the strategy's natural stop distance fits that budget.
- **Leverage:** effective exposure is kept modest. Report notional exposure, margin use and the worst historical gap or spike, and never recommend high leverage because the account is small.
- **Loss limits:** a daily and weekly loss limit is defined before trading, plus a kill switch for forward trading (fixed in advance).
- **Multi-day holds:**
  - Open risk across all positions stays within the per-trade and daily limits, counting **gap risk**: a stop can be jumped by a weekend or news gap, so the loss can exceed the planned stop.
  - Margin use is reported for the maximum number of simultaneous positions.
  - Correlated positions (e.g. long EURUSD and long GBPUSD) count as one bet for risk purposes.
- **Owner risk rule (2026-10-08): small fixed risk, asymmetric reward.**
  - **Risk per trade:** a fixed amount (default **$4**, kept at ≤ 1-2% of equity as the account grows).
  - **Target:** at least **2x the risk** (1:2 reward-to-risk) unless a strategy's tested exit rule says otherwise.
  - **Daily loss limit:** 3 losing trades (default $12), then stop for the day.
  - **Position size** comes from the stop distance: `lots = risk_usd / (stop_pips x pip_value_per_lot)` (`engine/risk.py`), rounded **down** to the broker step (0.01, or 0.001 where nano lots exist). If even the minimum lot risks more than the budget, the trade is skipped.
  - **The bracket protects capital; it is not an edge.** With 1:2 the entry must win more than 1/3 of trades **after costs**. Every candidate is therefore tested under this exact bracket **against random entries on the same days and times** (`engine/bracket.py`, mandatory placebo). Only a signal that beats random under the owner's bracket can be adopted.
  - **Fill model:** stops fill at the stop price or worse; if a bar touches both stop and target, the stop is assumed first (conservative); news-minute stops fill at that minute's worst price (§8.1).
- **Survival is the metric**, not percentage return. Every candidate reports:
  - Monte Carlo probability of ruin at the proposed size;
  - worst drawdown, longest losing streak and recovery time;
  - realistic monthly outcome distribution (profitable, losing and flat months).
- **Broker realities** are checked before any live recommendation: regulation and legal access from Rwanda, minimum deposit, lot granularity, spreads and commissions, swap rules, execution type, funding and withdrawal costs. These are owner decisions, informed by the research; the capital vehicle never shapes the research.

---

## 16. Execution and cost model

- **Prices:** Dukascopy 1-minute **bid** bars with a bid/ask spread column (broker quotes, labelled as such). Long entries pay the ask; exits use the side actually traded.
- **Costs are measured, not assumed:** use the recorded spread per pair, per hour and around releases. The default all-in round trip until a real broker table is obtained (an engineering assumption):

| Pair | Assumed round trip (spread + commission + slippage), normal hours |
|---|---|
| EURUSD | 1.0 pip |
| USDJPY | 1.2 pips |
| GBPUSD | 1.5 pips |
| AUDUSD | 1.3 pips |
| USDCAD, USDCHF | 1.6 pips |
| NZDUSD | 1.8 pips |
| Crosses | 2.0-3.0 pips (pair-specific) |

- **Around releases** (±5 minutes), costs are higher: use the measured spread, plus 1-5 pips of slippage stress.
- **Rollover and swap** (for any hold past 17:00 New York):
  - Charge the daily swap for each night held (triple on the night into Saturday, usually Wednesday→Thursday).
  - Until a real broker swap table is obtained, model the swap as the **policy-rate differential** (owned BIS daily rates, known at the time) **minus a broker markup of 1%/yr on each side**. That makes both directions cost something when the differential is small. Retail swaps are often worse, so also run a stress case at 2x the markup.
  - The 17:00 New York window (16:55-17:10) is excluded for entries and exits, because spreads there are 3-10x wider (Phase 0).
  - Results are reported **with and without** swap, so it is clear whether a strategy lives on price moves or on interest.
- **Weekend gap:** for any weekend hold, apply the actual Friday-close → Sunday-open gap (stops fill at the open price, not the stop), and report the worst historical gap per pair.
- **Fill models:**
  - market orders cross the spread plus slippage;
  - limit orders fill only if price trades **through** the limit;
  - stop orders fill at the stop or worse.
- At 1-minute resolution every fill is an approximation, so report a best/worst bracket.
- **Entry-delay curve, always:** immediate, then 1, 2, 5 and 15 minutes late. The owner trades manually from Rwanda; an edge that needs instant reaction is EXECUTION-LIMITED unless automated.
- **Session times:** stored in UTC, reported in New York time with Kigali time (UTC+2) alongside. The Tokyo, London and New York sessions fall at about 02:00-11:00, 09:00-18:00 and 14:00-23:00 Kigali (DST-dependent; always computed with a timezone library).

---

## 17. Anti-overfitting rules

- **Declare families before looking:** a hypothesis with its variants. The family size is carried forward to validation (deflated Sharpe uses it).
- **No rescue:** a failed idea is not saved by conditions added after seeing results. A new condition needs an independent prior reason and becomes a new candidate.
- **No parameter fishing:** structured exploration of declared families only. "Try everything until something works" is forbidden.
- **Replication beats optimisation:** another period, currency or regime is worth more than squeezing the original sample.
- **None of these alone is a discovery:** a nice chart; a high win rate; a large backtest return; one significant year; one parameter value but not its neighbours; working only after removing bad days; "the model found it".
- **Discovery never computes on validation or sealed data.**
- **A rule found after seeing results is labelled a discovery,** never presented as predetermined.

---

## 18. Data quality

Before serious use, each dataset gets checks recorded in `reports/ledgers/DATA_QUALITY_REPORT.md`:
- timestamps and time zone;
- session coverage, missing and duplicate bars;
- bad ticks, flat or stale quotes;
- spread anomalies and weekend gaps;
- vendor differences (second source where practical);
- revisions and first-print availability;
- publication-time verification.

New analysis code is verified against a hand-built boundary case before its real-data output is trusted.

---

## 19. Acceptance and rejection criteria

**Classification** (use exactly these):

| Status | Meaning |
|---|---|
| SUPPORTED | Passed one-shot validation and its falsification tests |
| ROBUST | SUPPORTED, and also stable across years, nearby parameters, currencies and costs |
| TRADABLE | Net-profitable on validation or forward data at small-account size, with acceptable ruin risk |
| PROMISING | Strong discovery evidence, not yet validated |
| EXPLORATORY | Early interest |
| MECHANISM UNRESOLVED | Empirical, no credible economic chain yet (needs two independent validations) |
| UNDERPOWERED | Too few observations; power plan attached |
| MARGINAL | Some evidence, insufficient |
| NULL | No meaningful evidence in the information tested |
| REJECTED | Failed validation or falsification |
| DATA-LIMITED | Not fully testable with owned or free data |
| EXECUTION-LIMITED | Real but not capturable at realistic latency or cost |
| OBJECTIVE-INCOMPATIBLE | Real but outside the holdable horizon (multi-week) or the small-account objective |
| ARTIFACT | Caused by an error (lesson recorded as a standing check) |

**A candidate relationship is accepted into the live framework only if all hold:**
1. **Point-in-time verified:** every input available before the decision.
2. **Beats its naive baseline** in discovery, in both halves and most years.
3. **Passes one-shot validation** (V1, plus V2 or V3 where possible) and its falsification tests.
4. **Credible economic chain** (§7), or two independent validations if the mechanism is unresolved.
5. **Survives costs** at realistic spreads, slippage and entry delay.
6. **Fits small-account sizing and risk** (§15).
7. **Forward or paper record** consistent with history under a pre-specified sequential rule.
8. **The owner decides** on deployment.

---

## 20. Research logging

- **Pre-registration:** `reports/PREREG_<ID>.md` written **before** data are joined to outcomes. It records the hypothesis, chain, data, timing rules, test statistic, pass criteria and falsification tests.
- **Ledgers** (`reports/ledgers/`):

| Ledger | Holds |
|---|---|
| `SOURCE_REGISTRY.md` | Every information source with its timing and status (§10) |
| `INFORMATION_AVAILABILITY_LEDGER.md` | First-known and revision timing facts per source (§5) |
| `CHAIN_LEDGER.md` | Economic-chain evidence per category and currency (§7) |
| `CANDIDATE_LEDGER.md` | Live candidates, their freeze records and validation sets used |
| `NULL_LEDGER.md` | Every null, with the information layer tested and what could revive it |
| `ARTIFACT_LEDGER.md` | Results caused by errors, with the lesson |
| `DATA_QUALITY_REPORT.md` | Dataset checks (§18) |
| `TRADE_JOURNAL.csv` | Forward/paper trades with information, state, setup, execution, outcome |

- `reports/RESEARCH_LEDGER.md` (the older append-only ledger) stays as the record of earlier programs. New work uses IDs **FXF-1, FXF-2, ...**.
- **Revision log:** one row per result at the end of this file (v4.x).
- **Every serious result records:** ID; data and code version (script path); sample designation (discovery / V1 / V2 / V3 / forward); result; classification; reason.
- **Plain-language note** for the owner per result: `reports/RESEARCH_NOTES_FOR_OWNER.md`.

---

## 21. Strategy-development procedure (phases)

Each phase ends with a written gate decision. A failed gate stops that branch and records where the chain broke.

| Phase | Work | Gate |
|---|---|---|
| **0 Inventory** | Owned data (prices, spreads, macro), free sources reachable, the PIT helper ported with tests, data-quality checks | Data fit for purpose |
| **1 Information ecosystem** | Per-currency source map; Source Registry; timing facts; which raw or early series exist for free with first-print history from 2020 | A testable, PIT-clean information set exists per currency (or documented DATA-LIMITED) |
| **2 Information → FX** | Per category: surprise vs PIT expectation → FX reaction, speed and persistence (§11), vs baselines; discovery 2020-23 | At least one category shows a response that is not fully priced instantly |
| **3 Currency state** | Build candidate state representations (§9); test relative state → next-session relative performance vs baselines | State adds value beyond price momentum, reversal and carry |
| **4 Participation / catalysts** | Do catalysts plus state predict participation and follow-through? | Follow-through is measurable and slower than the first minute |
| **5 Technical entry** | Pre-declared entry templates on state-selected pairs vs random entries | Entry beats the random-entry placebo after costs |
| **6 Full chain** | Walk-forward 2020-23 of the complete daily process | Positive net result, stable by year |
| **7 Validation** | One-shot V1 (2024-25), then V2 (2015-19) or V3 (2026) | Passes with falsification tests |
| **8 Small-account engineering** | Sizing, loss limits, ruin Monte Carlo, broker realities, entry-delay curve | Survivable at $100-500 with realistic costs |
| **9 Forward** | Paper/demo trading with the daily process and journal, pre-specified monitoring rule and kill switch | Forward record consistent with history |
| **10 Live** | Owner decision | — |

**Work order:** phases 0-1 first. Skipping to technical entries before the information layers are tested is not allowed.

---

## 22. AI operating instructions

**Session start:**
1. Read this file.
2. Check the ledgers live; never trust snapshots.
3. Check owner instructions in memory.
4. Pick the highest-information-value next step in the phase order, and say why.
5. Ask before major architectural changes.

**Never:**
- invent data, availability or results;
- use future information or revised values unknowingly;
- treat exploratory results as validated;
- optimise after seeing validation;
- assume "good news = currency up";
- assume a mechanism because it sounds plausible;
- assume correlation is causation;
- force the strategy to work;
- act against an owner data instruction.

**Always:**
- state assumptions and data limitations;
- reconstruct information chronologically;
- compare against naive baselines and random entries;
- report negative results and where the chain breaks;
- verify new code against a boundary case;
- keep research code as production code (one feature library and decision function for backtest and live);
- report each result in plain language for the owner;
- question any rule here when evidence justifies it.

---

## 23. EURUSD + USDJPY focus program (v5.0, owner direction 2026-11-09)

The owner moved the active research direction from MNQ to **EURUSD and USDJPY**, asking for it to be done "extensively, in all we can". Everything in §0-§22 still applies. This section adds four rules.

1. **Focus.** New work is on EURUSD and USDJPY. Other pairs are used only as held-out replication (§13), never as discovery targets, and are never pooled to manufacture sample size. New IDs: **FXE-1, FXE-2, ...**
2. **Data (owner decision 2026-11-09).** Primary source: the owned Dukascopy 1-minute bid bars with spread, plus ticks (labelled broker/ECN quotes). **Before any candidate is called PROMISING, it is re-checked on a second, free, independent source: FXCM's public 1-minute bid/ask candles** (`candledata.fxcorporate.com/m1/<PAIR>/<YEAR>/<WEEK>.csv.gz`, UTC, no registration; verified independent in FXE-8), downloaded with a generic client name (never the owner's email). **HistData.com is not independent:** once its clock is aligned (EET broker-server time minus 7 h, not the documented fixed UTC-5) it is identical to Dukascopy (FXE-8). A result that does not reproduce in sign and rough size on the second source is DATA-LIMITED. No purchases. The 2026 files stay sealed (V3) and are not read during discovery.
3. **Counterparty block (owner principle 2026-11-05, MNQ RESEARCH_RULES.md §37), required in every pre-registration before any data are joined:** statistical, economic, counterparty (who is on the other side, their incentive or constraint, where they need liquidity) and execution questions; what would make the other side wrong; which decision-time evidence shows them becoming vulnerable; and at least one **testable prediction that a pure-noise pattern would not make**. A counterparty story is a hypothesis, never evidence.
4. **Do not rediscover.** The inventory `reports/FXE_PRIOR_WORK_INVENTORY.md` lists the roughly 200 earlier tests on these two pairs (pre-v18 Phase 5 hypotheses A-OO, FX_H1-H53, MACRO-1..32, FXF-1..19). A new study must be new against it or state a reopening reason (§17).

**Small-account fit (why FX):** micro (0.01) and nano lots make a fixed risk of $4-$10 per trade feasible with natural stop distances, which MNQ could not offer at $500. This changes feasibility, not the edge question.

---

## REVISION LOG

| Version | Change |
|---|---|
| **4.0** | **Complete rewrite on owner direction (2026-10-07): FX fundamental-to-technical research framework.** It replaces v3.5 (archived verbatim at `reports/archive/RULES_v3_5_MACRO_FIRST_FINAL_BEFORE_V4_REBUILD_ARCHIVE.md`). Fundamentals choose direction, currencies and reason; technical analysis chooses only the entry. Raw and early point-in-time information is preferred over official reports. The economic chain runs from information to currency demand, then participation, pair selection, technical entry and a small-account ($100-500) intraday trade. Discovery covers 2020-23; validation uses 2024-25 (disclosed as inspected by earlier programs), 2015-19 as an independent era, 2026 sealed, and forward paper trading. Prior evidence (32 null macro screens, the nowcast earliness-without-impact result, the marginal USD reconstruction, the carry premium, MNQ era failures) is carried as clues. Owner rules carried: never Yahoo, no data purchases, email not shared. The MNQ program is paused. |
| **4.1** | **Phase 0 complete; Phase 1 started (2026-10-07).** Phase 0 (`reports/phase0/PHASE0_INVENTORY.md`): 7 USD majors, 1-minute bid + spread, 2015-2025 (3.3 GB). 0 duplicates; no intra-week gaps; flat minutes 1-8% (USDCHF highest); median spreads EURUSD 0.2-0.5 pip to NZDUSD/USDCAD about 1.2; **17:00 NY rollover spreads 3-10x wider**. Dukascopy spreads are tighter than retail, so the §16 cost defaults stay as base case and measured spreads as best case. PIT helper ported with a new `release_first_known()` (local-clock releases, each country's DST); 8 PIT tests pass, suite 34 passed. 2026 raw files untouched (V3 sealed). Phase 1: `reports/ledgers/SOURCE_REGISTRY.md` holds 22 candidate early/raw sources across the 8 currencies, with honest status (PIT-verified / to verify / DATA-LIMITED). **New direct currency-demand sources:** Japan MoF weekly cross-border securities flows 2005-2026 (**PIT-verified**: Internet Archive copies of 2021-12 and 2022-07 show only the latest 3 weeks revised, by <1%) and SNB weekly sight deposits 2009-2026 (publication-time history to verify). ALFRED vintages confirmed for the Philadelphia Fed survey; ADP has none before about 2025 (DATA-LIMITED for 2020-24). Point-in-time consensus forecasts and timestamped news are paid (DATA-LIMITED). |
| **4.2** | **Holding period updated (owner, 2026-10-07): FX trades continuously Sunday 17:00 to Friday 17:00 New York, so there is no daily close gap; the 'flat by end of day' rule was stricter than FX needs.** The holding period is now **discovered** (minutes to a few days within the trading week); intraday is studied first, but valid 1-5 day effects are in scope. What still costs: daily **swap** (modelled as the PIT policy-rate differential minus a 1%/yr markup each side, stress at 2x; results with and without swap), the **rollover window** 16:55-17:10 NY (3-10x spreads) excluded for entries and exits, and **weekend gaps** (default flat before the Friday close; weekend holds only with measured gap risk; stops fill at the Sunday open). Small-account rules extended to gap risk, margin and correlated positions. Conclusions B-D and OBJECTIVE-INCOMPATIBLE redefined around holdable horizons (multi-week = incompatible). Edits: §1, §2, §3, §14, §15, §16, §19. |
| **4.3** | **FXF-1 (Phase 2, first test; pre-registered `reports/PREREG_FXF_1_MOF_FLOWS_USDJPY.md`; `scripts/fxf_1_mof_flows_usdjpy.py`; discovery weeks 2020-2023, n=209): Japan MoF weekly net securities flows (yen demand) -> USDJPY after publication.** F1 (24 h) rho -0.017 (p .40), F2 (to Friday) +0.020; years flip; trade (\|z\|>1, 64 trades) -7.9 pips net (2020-21 +2.0, 2022-23 -19.8); Holm 1.0. **Positive control fails:** flows are unrelated even to the same week's USDJPY move (rho -0.019), so the chain breaks at link 6 (price response), not just at forecasting. Placebo -0.12. **NULL.** Boundary check passed (week ending 2020-05-09 -> published 2020-05-14 08:50 JST). Data-quality finding: whole days with a missing ask side on all pairs (about 1-8 days per pair-year); rule: median-spread fill, disclosed. |
| **4.4** | **FXF-2 (pre-registered `reports/PREREG_FXF_2_SNB_SIGHT_DEPOSITS_CHF.md`; `scripts/fxf_2_snb_sight_deposits.py`; weeks 2020-2023, n=207): SNB weekly sight-deposit change (intervention proxy) -> USDCHF after a conservative Monday 17:00 Zurich publication time.** G1 (24 h) rho +0.047 (p .25), G2 (to Friday) 0.000, years mixed; trade -18.5 pips net (44 trades); Holm .75-1.0. Lean-against control (same-week move) also flat (-0.10 / +0.11 by half), consistent with the disclosed post-2022 confound (policy operations). EURCHF (synthetic) 0.000. **NULL.** Boundary check passed. **Pattern after FXF-1/2:** published weekly flow data (MoF portfolio flows, SNB deposits) shows no price relationship at weekly resolution, even contemporaneously. |
| **4.5** | **FXF-3 (pre-registered `reports/PREREG_FXF_3_US_CLAIMS_USD.md`; `scripts/fxf_3_us_claims_usd.py`; new shared helper `engine/usd_index.py`; releases 2020-2023, n=195): US jobless-claims first-print surprise -> USD (7-pair index).** **The information is real:** the reaction in the first 5 minutes is rho -0.30 (p < .001), by year -0.08 / -0.21 / -0.34 / -0.41 (stronger as the Fed focused on labour). The descriptive minute split shows it is **priced within about 60 seconds** (minute 1 -0.32, minutes 2-5 about -0.11 n.s., 08:35-09:30 -0.05). Follow-through 08:35->12:00 -0.10 (same sign both halves, Holm .24) -> MARGINAL; next day -0.01 -> NULL; EURUSD trade -2.7 pips net. **Classification: EXECUTION-LIMITED** (manual), follow-through MARGINAL. **Clue carried forward:** the market's sensitivity to a given information type changes by regime, so 'what the market currently cares about' is a candidate STATE dimension (§9), to be pre-registered with its own prior, not fitted. |
| **4.6** | **FXF-4 (pre-registered `reports/PREREG_FXF_4_US_EARLY_STATE_USD.md`; `scripts/fxf_4_us_early_state_usd.py`; new data: Philadelphia Fed first prints from ALFRED vintages on each release day, `scripts/fxf_fetch_philly_first_prints.py`, 62 months, 1 schedule mismatch (2022-11) dropped and disclosed; payrolls and GDPNow copied from the MNQ project): accumulated 20-day US early-information state (claims, payrolls, Philly, GDPNow revisions; equal weights, no fitting) -> USD index.** 915 days 2020-23. U1 (next day) +1.4 bp/SD (p .27) -> NULL; 1-day EURUSD trade -0.3 pips -> NULL. **U5 (5 days) +7.6 bp/SD (HAC p .043, one-sided .022, Holm .068), with momentum +7.6 (p .045), both halves positive (+5.9 / +7.5), yearly rho 0.00 / 0.10 / 0.06 / 0.25** -> **MARGINAL** (slow multi-day drift consistent with the framework's slow-absorption hypothesis; 2023-heavy, like the earlier USD reconstruction). Boundary check passed (a 2021-06-04 payrolls release is included in that day's 17:15 state). Not yet a candidate: a 5-day trade rule must be defined and frozen before any validation (V1 2024-25), with a power check first. |
| **4.7** | **FXC-1 frozen and REJECTED on the independent era (`reports/FREEZE_FXC_1_US_STATE_WEEKLY.md`; `scripts/fxc_1_validate.py`).** The rule (FXF-4 state at Monday 17:15 NY, \|Sz\|>1 -> EURUSD to Friday 16:00, swaps charged) was frozen before any validation data was touched. A power check chose V2 2015-2019 (about 75%) over V1 (about 45%). Data were completed first (payroll first prints 2014-2019 from the BLS archive incl. two releases missing from the index, verified; Philly 2013+). **V2 one shot:** 93 trades, net -2.25 pips (ex-swap -0.37), p .57, years mixed, mirror -3.0, placebo 95th pct not beaten, weekly rho -0.016 -> **FAIL, REJECTED**. The 2020-23 multi-day drift is era-specific (as were the earlier USD reconstruction and the MNQ 2020s patterns). Phase 2 tally: 4 families (FXF-1..4): flows null (x2), claims real but priced in about 1 minute (EXECUTION-LIMITED), accumulated US state 2020s-only. |
| **4.8** | **FXF-5 (pre-registered `reports/PREREG_FXF_5_RELEASE_REACTION_FOLLOWTHROUGH.md`; `scripts/fxf_5_release_reaction_followthrough.py`; two-era discovery 2015-2023, 569 events: 460 claims, 112 NFP, 104 CPI): does a strong first reaction (08:29->08:31 USD index, causal z) continue?** F1 (08:32->12:00) rho +0.008, F2 (-> next day) +0.031; signs mixed across the 4 sub-periods; by type all near 0; large reactions (\|z\|>1, n=102) continue 48% of the time; EURUSD follow trade -3.1 pips (sub-periods -2.1 / -6.8 / +2.2 / -6.4); placebo at 07:30 +0.036; Holm .70-1 -> **NULL** (two-era). The rejected FXC-1 was deliberately not 'rescued' with a sensitivity condition (rescue rule; V2 spent for that family). **Phase 2 conclusion so far:** public US release information is real but fully priced within about a minute, and neither the first reaction nor the accumulated state gives a lasting, era-stable lead. |
| **4.9** | **FXF-6 (pre-registered `reports/PREREG_FXF_6_FOMC_DIGESTION.md`; `scripts/fxf_6_fomc_digestion.py`; two-era 2015-2023, 57 scheduled FOMC meetings after an 8-meeting warm-up; low power disclosed): does the USD keep digesting a Fed decision after the press conference?** Q1 (next day) rho +0.11 (p .42), sub-periods +0.03 / -0.20 / -0.01 / +0.23; Q2 (+3 days) +0.07, signs flip; EURUSD follow trade 18 trades, mean +9.7 but median -13.6 (+27 / -53 / +20 / +29 by sub-period); the knee-jerk does not systematically reverse (rho +0.02). Holm .62 -> **NULL**. |
| **4.10** | **FXF-7 (pre-registered `reports/PREREG_FXF_7_ECB_DIGESTION.md`; `scripts/fxf_7_ecb_digestion.py`; two-era 2015-2023, 63 decisions): ECB decision-day EURUSD move -> continuation.** New data: `data/events/ecb_monetary_policy_decisions.csv`, 8 scheduled decisions a year 2014-2025 from the ECB's own archive fragments (meeting accounts, which the archive lists from mid-2022, and the unscheduled 2020-03-18 evening announcement excluded; 2023 matches the published calendar). A window of 13:44-16:30 Frankfurt covers both the pre-2022 (13:45) and post-2022 (14:15) release times (PIT-safe). E1 (next day) +0.07, sub-periods +0.43 / +0.03 / -0.30 / 0.00; E2 +0.07 (flips); trade -1.7 pips (17 trades). Holm .85 -> **NULL**. |
| **4.11** | **Review 1 after 7 families (`reports/FXF_REVIEW_1_2026-10-07.md`).** Public fundamental information moves FX strongly (FXF-3 first minute), but at 1-minute resolution and later it is priced within about a minute. Accumulated/slower components are era-specific (FXC-1 failed 2015-19); flows (FXF-1/2) and central-bank digestion (FXF-6/7) are null. **Binding constraint: speed** for manual trading of public scheduled information. **New free route identified:** Dukascopy publishes free **tick-level** bid/ask history (unlike MNQ, where sub-minute data was paid). The next test, **FXF-8**, measures capturability inside the first minute after US 08:30 releases with real tick spreads and realistic automated latencies. A polite background fetcher (`scripts/fxf_fetch_release_ticks.py`, 2,608 hour-files, EURUSD + USDJPY, 2015-2023 release days only) is running; Dukascopy is intermittently refusing connections. Any edge found there would require **automated execution** (owner and broker decision). Manufacturing check clean. |
| **4.12** | **FXF-8 pre-registered BEFORE any tick data existed (`reports/PREREG_FXF_8_RELEASE_TICK_CAPTURABILITY.md`; 0 files on disk when written).** Automated-reaction rule inside the first minute after US 08:30 releases: the move ≥ 3 pips at +5 s, entry +0.5 s latency at the real ask/bid, exit at 60 s; real tick spreads + 0.5 pip commission + 1 pip stress; two-era (all 4 sub-periods > 0, pooled p < .05). Capturability curve Δ = 1-30 s and the spread profile are descriptive. New code: `engine/ticks.py` (bi5 tick decoder) with `tests/test_ticks.py` (synthetic round-trip boundary test: ms timestamps, price scaling, empty files; 2 passed); `scripts/fxf_8_release_tick_capturability.py` (with a `--coverage` mode that shows no outcomes). Tick download running (6 of 652 release days at the time of writing). |
| **4.13** | **FXF-8 data plan adjusted before any outcome was seen (pre-registration addendum 2026-10-08).** Dukascopy throttling allowed only about 8 release days in many hours. Changes: (1) fetch only the UTC hour containing 08:30 NY (the rule exits by 08:35), halving the job to 1,304 files; (2) a fixed random fetch order (seed 7) so partial data is balanced across years and pairs; (3) a run rule: once ≥ 60% of release days in every sub-period have files, run once on what is available (no re-run on more data); if never reached, report DATA-LIMITED. The analysis loads the single hour; `--coverage` reports by sub-period (outcomes still unseen). |
| **4.14** | **FXF-9 (pre-registered `reports/PREREG_FXF_9_AUD_LABOUR_ATTENTION.md`; `scripts/fxf_9_aud_labour_attention.py`; new data `data/events/abs_labour_force_releases.csv`, 49 ABS release dates 2020-23 from each release page, all Thursdays): the attention hypothesis (a less-watched release in the thin Asian session is absorbed more slowly).** The release clearly moves AUDUSD (12.8 bp in 2 minutes vs 1.7 bp an hour earlier), but follow-through is absent: A1 (to 16:00 Sydney) +0.05, A2 (to the London open) +0.16, halves differ, Holm ≥ .48; trade 12 events, median -2 pips; placebo +0.28. **NULL** (low power, about 42 events). Boundary passed (11:30 AEDT = 00:30 UTC). Even less-watched data is absorbed quickly. FXF-8 tick coverage about 3% (Dukascopy throttling). |
| **4.15** | **FXF-10 (pre-registered `reports/PREREG_FXF_10_SENSITIVITY_PREDICTS_REACTION_SIZE.md`; `scripts/fxf_10_sensitivity_reaction_size.py`; two-era 2015-2023, 426 claims releases): does recent sensitivity (rolling 20-release rho of reaction vs surprise) predict the SIZE of the next reaction?** A magnitude/watchlist question, not direction. W1 pooled rho +0.177 (p .0002, Holm .0002), median reaction 1.9x / 2.6x / 3.1x baseline noise by sensitivity tercile; but by sub-period +0.03 / +0.17 / -0.01 / +0.22 -> **fails the two-era bar (MARGINAL)**, largely a 2022-23 level effect. W2 (surprise releases) +0.07 (n.s.). Usable at most as a descriptive watchlist hint; it does not address the speed constraint. Started the self-paced research loop (owner: keep running); FXF-8 tick coverage about 5%. |
| **4.16** | **New §8.1 Pre-release anticipation positioning (owner, 2026-10-08):** accumulate the information state before a scheduled release, form an expected direction, enter BEFORE the release with a pre-defined stop. Rules added: anticipation uses only the information state at entry; the test is whether the view beats the market's own expectation (the hit rate vs the release-window move is the key diagnostic; chance 50%); stops are modelled realistically through news (a breach in the release minute fills at that minute's worst price); with and without stop; pre-declared entry/exit times; small-account sizing; two-era validation. |
| **4.17** | **FXF-11 (pre-registered `reports/PREREG_FXF_11_CPI_ANTICIPATION.md`; `scripts/fxf_11_cpi_anticipation.py`; first §8.1 test; 108 CPI releases 2015-2023): anticipate CPI from the Cleveland Fed nowcast (day before) vs the last print, sell/buy EURUSD at 08:00 ET, 15-pip stop, exit 09:00.** Net -3.35 pips with stop (median -12.2; 50% stopped), -3.88 without; sub-periods -7.1 / -2.1 / -0.4 / -1.9; **hit rate 44.4%** (2015-19 48%, 2020-23 40%); strong signals (\|z\|>1) 32% (post-hoc, not usable); pre-release drift +1.1 bp (n.s.). **FAIL, NULL.** Reading: the public nowcast is already in the market's expectation; the release moves on the part the nowcast did not know (consistent with MNQ v23.58: surprise vs nowcast drives the reaction). The chain breaks at link 3. |
| **4.18** | **FXF-12 (pre-registered `reports/PREREG_FXF_12_NFP_ANTICIPATION.md`; `scripts/fxf_12_nfp_anticipation.py`; second §8.1 test; 108 payroll releases 2015-2023): anticipate payrolls from the 4-week change in jobless-claims first prints, same trade mechanics as FXF-11.** Net -7.52 pips with stop (64% stopped: payrolls whipsaw through a 15-pip stop), -0.45 without; sub-periods -14.5 / +1.1 / -4.6 / -8.5; **hit rate 43.5%** (45% / 42%); strong signals 47%; ex-COVID -8.1. **FAIL, NULL.** Two release types (CPI, payrolls) now show the same pattern: public accumulated pre-release information predicts the release-time direction **worse than chance**, because it is already in the market's expectation. A stop cannot rescue a sub-50% hit rate, and on payrolls it adds whipsaw losses. |
| **4.19** | **Owner risk rule added to §15 (2026-10-08): small fixed risk with asymmetric reward.** Default $4 risk per trade (≤ 1-2% of equity), target ≥ 2x risk (1:2), daily stop after 3 losses ($12). Position size from stop distance, rounded down to the broker step (skip the trade if the minimum lot exceeds the budget). The bracket protects capital but is not an edge: every candidate must beat **random entries under this exact bracket**. New tested code: `engine/risk.py` (pip values and lot sizing; boundary tests: $4 / 40 pips EURUSD = 0.01 lot; 50 pips -> skip, or 0.008 with nano lots; USDJPY 150 / 30 pips = 0.02) and `engine/bracket.py` (stop/target/time-stop on bid+spread bars; stop-first when one bar touches both; boundary tests). 14 tests pass. |
| **4.20** | **FXF-13 (descriptive, declared before running, `reports/PREREG_FXF_13_OWNER_BRACKET_CHECK.md`; `scripts/fxf_13_owner_bracket_check.py`): existing signals under the owner's bracket (EURUSD stop 40 / target 80 pips = $4 / $8 at 0.01 lot, time stop 16:00 NY) vs random entries (1,000 shuffles), 2015-2023.** S1 CPI anticipation n=108: +0.17 pips (+$0.02 per $4 risk), 2015-19 +1.7 / 2020-23 -1.8, random 95th pct +7.9; S2 payrolls anticipation: -5.9 pips; S3 strong-reaction follow n=101: -1.3 pips. **None beats random**; most trades end at the stop or the time stop (targets hit only 8-13%). The verdicts of FXF-5/11/12 are unchanged; the harness is now the standard gate for any FX entry candidate. |
| **4.21** | **FXF-14 (pre-registered `reports/PREREG_FXF_14_FED_NET_LIQUIDITY_USD.md` incl. a pre-join addendum moving all components to the Fed's H.4.1 because FRED was unreachable; `scripts/fxf_fetch_fed_liquidity.py` (not used; FRED blocked), `scripts/fxf_14_fed_net_liquidity_usd.py`; two-era 2015-2023, 434 weeks; 2024-25 untouched): Fed net liquidity (WALCL − TGA − ON RRP, Wednesday levels, known Thursday 16:30 ET) → 7-pair USD index the following week.** New data: `data/fed_liquidity/h41_nl_2013_2023.csv` (boundary checks passed). L1 (1-week change) rho −0.059, 2020-21 positive → FAIL. L2 (4-week change) rho −0.111 (Holm .021), negative in all 4 sub-periods (−0.03 / −0.09 / −0.07 / −0.24), beats the shuffle placebo; contemporaneous rho −0.094, autocorrelation 0.80. **But the pre-registered falsification fails:** the EURUSD trade at \|z\| > 1 loses −18.1 pips (mirror +10.7). Post-hoc description: non-monotone; the top fifth of liquidity rises is followed by a weaker USD in all 4 sub-periods, but the extreme tails reverse. **MARGINAL**, not a candidate; no rescue (a top-fifth rule would be a new, independently justified pre-registration for V1). Tick downloader for FXF-8 relaunched (one process). |
| **4.22** | **FXF-15 FX forced-flow map (pre-registered `reports/PREREG_FXF_15_FIX_FLOW_MAP.md`; `scripts/fxf_15_fix_flow_map.py`; two-era 2015-2023; 2024-25 untouched; motivated by the MNQ auction findings ODM1/OER1).** 8 fixed-clock tests: gotobi Tokyo-fix pre-fix long and post-fix short (USDJPY), Tokyo-fix fade, ECB 14:15 fade (EURUSD), NY 10:00 option-cut fade (EURUSD, USDJPY), London-open first-5-minute momentum (EURUSD, GBPUSD). **All FAIL (Holm .63-1.0).** The famous gotobi pre-fix USD drift existed in 2015-17 (+1.1 pips) and has been negative since (decayed). The post-fix unwind is tiny but consistent in sign (+0.8 pips, all 4 sub-periods positive, p .33). Other windows: gross ≈ 0 or negative; none beats random. **NULL.** Disclosed: no 2014 file, so 2015 H1 is threshold warm-up; Japanese holidays not modelled. |
| **4.23** | **FXF-16 session-open momentum with the owner's $10-fixed-risk structure (owner request 2026-10-14; pre-registered `reports/PREREG_FXF_16_SESSION_OPEN_MOMENTUM_SMALL_RISK.md`; `scripts/fxf_16_session_open_momentum.py`; 7 majors, two-era 2015-19 + 2020-23, bid+spread costs + 0.2 pip; 2024-25 untouched).** First-5-minute move at the London 08:00 and NY 09:30 opens (top tercile, causal) → follow to 15:59 local; X1 no stop, X2 stop 0.25 × ADR20 (about 14-24 pips) + trail at 1R after +1R. 10,102 trades (about 4.3 per day across pairs). **All 4 pooled tests negative in BOTH eras:** LON X1 −0.025R, X2 −0.029R; NY X1 −0.066R, X2 −0.067R; Holm 1.0. At $10 risk per trade: −$0.25 to −$0.67 per trade, −$0.5 to −$1.4 per day. Per pair, no cell is positive in both eras for both exits except USDJPY London (descriptive, 1 of 28, not selected). The MNQ opening-auction continuation (ODM1) does not exist in FX majors. **NULL.** |
| **4.24** | **FXF-8 run once, as pre-registered (coverage reached ≥ 60% in every sub-period for both pairs: EURUSD 0.69-0.76, USDJPY 0.68-0.73; `scripts/fxf_8_release_tick_capturability.py`; Dukascopy ticks; 597 US 08:30 release events 2015-2023).** Spreads widen only briefly (EURUSD median 0.6 → 0.8 pips at +1 s, 0.3 by +60 s). **PRIMARY (signal at +5 s, 500 ms latency, exit at 60 s): 396 trades, −1.96 pips net, −2.96 with the 1-pip stress, negative in all four sub-periods (−5.76 / −3.33 / −0.27 / −0.62); EURUSD −0.82, USDJPY −4.79 → FAIL.** Capturability curve: no Δ (1-30 s) or exit (60 / 300 s) is positive for both pairs (best EURUSD at Δ = 2 s +1.9 / +2.4 pips before stress; USDJPY negative everywhere). **NULL**: the release move is not capturable by an automated retail reaction even inside the first minute; the information is priced faster than a 0.5 s retail round trip. The FXF-3 "priced within a minute" finding stands, and there is no tradable sub-minute component. 2024-25 untouched (no survivor). The tick downloader is retired. |
| **4.25** | **FXF-17 home-hours weakness (Breedon-Ranaldo time-of-day segmentation; pre-registered `reports/PREREG_FXF_17_HOME_HOURS_WEAKNESS.md`; `scripts/fxf_17_home_hours_weakness.py`; 6 majors, 2015-2023 in 4 sub-periods, measured bid+spread + 0.2 pip; 2024-25 untouched).** The data start was corrected from 2014-12-28 to 2015-01-01 (no 2014 files), before any result was seen.<br>• Window A, Asia 19:00-02:00 NY (JPY/AUD/NZD predicted weaker): gross **−1.12 bp, the opposite sign in all 4 sub-periods** (Asia-Pacific currencies firm in their own hours); net −2.64.<br>• Window E, Europe 03:00-08:00 (EUR/GBP/CHF weaker): gross +1.27, positive in all 4 sub-periods, but net only +0.39 (p .25; 2020-21 −0.70; stress +0.04).<br>• Window U, US 12:00-16:30 (USD weaker): gross +0.20, net −1.00.<br>Holm .76-1.0 → **0/3 PASS, NULL.** The window-E gross is not home-currency specific: the wrong-home control shows the same USD firmness, +0.83 bp. It is a small general European-morning USD drift, below retail cost. Code note: the sign-placebo percentile printed NaN (a NaN leg value); it does not affect the verdict, because every window fails the p-value and sub-period gates first. |
| **4.26** | **FXF-18 US equity opening move → risk currencies for the rest of the session (pre-registered `reports/PREREG_FXF_18_EQUITY_OPEN_RISK_FX.md`; `scripts/fxf_18_equity_open_risk_fx.py`; signal = Nasdaq 09:30-09:34 move, ODM1 definition, CFD 2015-19 / MNQ 2020-23; basket long AUD/NZD/CAD vs USD, short JPY/CHF in the risk direction, 09:35 → 15:59 NY).** 808 trade days. The positive control holds: FX moves with equities in the same 5 minutes, +1.46 bp. But the follow-through is **gross −0.70 bp, net −2.01** (p .999), negative in all 4 sub-periods net; no leg is positive. The 11:30 placebo is also about 0. → **NULL.** The Nasdaq opening-auction continuation (ODM1) is equity-specific; FX prices the risk signal at once and does not drift with it. |
| **4.27** | **FXF-19 US equity closing push (15:29-15:59) → risk-currency fade overnight, 17:15 → 03:00 NY, Mon-Thu (pre-registered `reports/PREREG_FXF_19_EQUITY_CLOSE_OVERNIGHT_FX.md`; `scripts/fxf_19_equity_close_overnight_fx.py`; the FX analogue of MNQ OER1).** 618 nights. Gross +0.75 bp (sub-periods +1.97 / +1.73 / −1.12 / −0.10, i.e. absent in 2020-23, where the MNQ effect lives); net −2.30 bp (spreads just after rollover are still wide; the measured cost exceeds the §16 stress). The 13:29-13:59 placebo is about 0. → **NULL.** **Cross-market conclusion (FXF-18/19):** the MNQ auction effects (ODM1, OER1) do not transmit to FX. |
| **5.0** | **Owner direction (2026-11-09): research moves from MNQ to EURUSD + USDJPY, "extensively, in all we can".** New §23 (focus program, IDs FXE-n): EURUSD and USDJPY are the discovery targets (other pairs only as held-out replication, never pooled); **data decision (owner 2026-11-09): owned Dukascopy 1-minute bid + spread and ticks as primary, and every candidate is re-checked on a second, free, independent source (e.g. HistData.com, generic client name) before it can be called PROMISING; no purchases; 2026 stays sealed (V3)**; the MNQ §37 counterparty block (statistical, economic, counterparty, execution; what makes the other side wrong; a prediction noise would not make) is required in every pre-registration; and a do-not-rediscover inventory `reports/FXE_PRIOR_WORK_INVENTORY.md` (about 200 earlier tests on the two pairs: Phase 5 A-OO, FX_H1-H53, MACRO-1..32, FXF-1..19; only magnitude results and a small multi-week carry premium survived). Small-account note: micro/nano lots make a $4-$10 fixed risk feasible, unlike MNQ at $500. MNQ program paused again. |
| **5.1** | **FXE-1: crowded yen-carry positioning x VIX shock -> USDJPY unwind (pre-registered `reports/PREREG_FXE_1_CROWDED_CARRY_SHOCK_USDJPY.md` with the counterparty block; `scripts/fxe_1_crowded_carry_shock_usdjpy.py`; discovery 2020-23 only; CFTC TFF leveraged money in yen futures, first-known Friday 15:30 ET; VIX shock = log change above the causal 80th percentile; short USDJPY 17:15 NY -> 1 or 3 business days, no weekend, swap charged).** 804 decision days, 165 shocks (77 crowded, 88 uncrowded). Boundary check by hand passed (2020-03-09). The standing missing-ask rule (median spread, 0.50 pip) was applied after two NaN exits appeared; it changed no conclusion. **H1: crowded-shock short −29.2 pips vs uncrowded −7.6 (D −21.6, one-sided p .96); H3: −37.2 vs −4.0 (p .98); Holm 1.0; negative in both halves; dose-response reversed (low / mid / high crowding −9.5 / −10.4 / −32.2 pips at H1) → FAIL, the OPPOSITE of the prediction.** In 2020-23, after a VIX spike with speculators crowded short yen, USDJPY kept **rising**, more so the more crowded. Reading (hypothesis, not tested): in this period positioning followed the rate-differential trend (crowding = trend), and the trend beat the shocks; forced carry unwinds were not the typical shock outcome. Not flipped into a 'follow the crowd' rule (no rescue; a new pre-registration with its own reason would be needed). V1 / V2 / V3 untouched. **NULL / REJECTED (reversed).** |
| **5.2** | **FXE-2: US Treasury auction demand -> USDJPY / EURUSD after 13:00 ET (pre-registered `reports/PREREG_FXE_2_TREASURY_AUCTION_FX.md` with the counterparty block: primary dealers absorbing weak auctions; `scripts/fxe_2_treasury_auction_fx.py`; auction file from the MNQ project, tenors 5-30y, S = mean causal z of bid-to-cover and indirect share; discovery 2020-23; 230 auction days, fewer than the ~330 estimated).** Boundary check by hand passed. **Positive control holds: S predicts the first-minute USDJPY move with the right sign (12:59 -> 13:01, Spearman −0.188, p .004; mean \|move\| 2.0 pips).** Follow-through: T1 USDJPY 13:01 -> 16:49 +0.40 pips net (median −0.50; p .38; halves −0.08 / +0.83; placebo 95th +1.31; dose not monotone); T2 to next day 12:59 +3.01 pips (both halves about +3, every year positive, but p .29 and below the placebo 95th +6.09; dose reversed, high-\|S\| days −6.4); T3 EURUSD +0.30 (p .39). Holm .88 → **0/3 PASS, NULL**. Delay curve: +0.4 / −1.2 / −1.9 pips at 13:01 / 13:04 / 13:14. Same as MNQ v23.22: **auction information is real and priced within about one minute** (EXECUTION-LIMITED for the first minute; no follow-through). V1 / V2 / V3 untouched. |
| **5.3** | **FXE-3: Bank of Japan decision digestion in USDJPY (pre-registered `reports/PREREG_FXE_3_BOJ_DIGESTION_USDJPY.md` with the counterparty block; `scripts/fxe_3_boj_digestion_usdjpy.py`; new data `data/events/boj_policy_decisions.csv`, 151 decisions 2011-25 from the boj.or.jp statement links, two folder patterns, incl. the unscheduled 2020-03-16 and 2020-05-22 meetings; discovery 2020-23, 33 decisions, all priced).** Knee-jerk = 08:00 -> 16:30 JST; follow in its direction from 16:30 JST. Boundary check by hand passed. **H1 −8.7 pips net (median −0.5, win 48%, p .70; halves +3.2 / −21.4); H3 −5.5 (median +9.4; halves +24.2 / −37.0); placebo 95th +21.2 / +29.4; Holm 1.0 → 0/2 PASS, NULL.** Without the 2022-09-22 intervention day: +2.2 / +2.1 (also nothing). Descriptive: BoJ days move more (median \|knee-jerk\| 28 vs 16.5 pips on other days: magnitude only); the 2022-23 surprises reversed as often as they continued. Same as FOMC (FXF-6) and ECB (FXF-7): **central-bank decisions are absorbed by the end of the press conference.** UNDERPOWERED caveat (n 33). V1 / V2 / V3 untouched. |
| **5.4** | **FXE-4: multi-lookback breakout confluence ("CTA trigger days": first daily close beyond the 20-, 60- and 120-day extremes together) -> 1-3 day continuation, EURUSD + USDJPY (pre-registered `reports/PREREG_FXE_4_CTA_BREAKOUT_CONFLUENCE.md` with the counterparty block and a pre-result addendum skipping Friday triggers; `scripts/fxe_4_cta_breakout_confluence.py`; discovery mid-2020 to 2023, no 2019 prices loaded).** 71 events (EURUSD 34, USDJPY 37); boundary check passed (EURUSD 2020-07-20 above its 120-day high). **H1 +1.16 bp net (median +1.64, win 52%, p .42; halves +1.4 / +1.0; both pairs positive) but far below the random-day placebo 95th (+9.6); H3 −3.41 bp (halves −14.6 / +3.9; placebo 95th +13.4); Holm .84 → 0/2 PASS, NULL.** Single-lookback (20-day-only) breaks −5.3 / −1.2 bp. Reading: the predictable trend-follower buying after confluence breaks is not visible after costs in 1-3 days; consistent with FX_H12 and the monthly momentum results (era-dependent, slow). V1 / V2 / V3 untouched. |
| **5.5** | **FXE-5: Japanese fiscal-year and half-year end (last 5 NY business days of March and September) -> yen buying (pre-registered `reports/PREREG_FXE_5_JAPAN_BOOK_CLOSE_USDJPY.md` with the counterparty block; `scripts/fxe_5_japan_book_close_usdjpy.py`; short USDJPY in five daily segments, no weekend or rollover held; discovery 2020-23, 8 events, disclosed as underpowered).** Boundary check by hand passed (2020-03-31 segment). Two placebo months (2020-12, 2023-12) lack a Christmas segment and drop out of the placebo average (disclosed; no event affected). **Mean −59.2 pips net, 2 of 8 positive (only 2020-03, COVID, and 2022-03); March −18.3, September −100.1; other month-ends −27.2, placebo 95th +44.0 → FAIL, wrong sign: USDJPY rose into Japanese book closing in 2020-23.** Continuous hold (with weekend gaps) −39.4 vs −14.9 at other month-ends. The folklore 'March repatriation' flow is not visible; the 2021-23 rate-differential trend dominated. **NULL** (UNDERPOWERED caveat). V1 / V2 / V3 untouched. |
| **5.6** | **FXE-6 (Eurozone flash HICP information accumulation, German state CPIs -> EURUSD) BLOCKED, DATA-LIMITED; no test run and no prices joined.** Free-source check 2026-11-09 (generic client name): the Eurostat dissemination API returns only current (revised) HICP values, with no flash first prints and no release timestamps; the Eurostat release-calendar page returns 404; Destatis GENESIS guest access (GAST) no longer works without an account, and an account would need the owner's email (owner rule: not sent). The owned investing.com calendar covers the US only. Without point-in-time first prints and actual release times the §5.1 information state cannot be reconstructed, so the study is not approximated (§4 rule 11). Prior evidence already suggests European releases would be priced within about a minute (FXF-3, FXF-5, FXF-8, FXE-2). Revival: a timestamped Eurozone calendar, or a manually built release-time list with first prints (owner decision). |
| **5.7** | **FXE-7 (volatility timing for the owner's $10 risk) NOT RUN: precondition not met.** The plan made it conditional on a surviving direction signal; FXE-1..5 produced none (FXE-6 blocked). Sizing or stop-width rules applied to a zero-edge entry cannot create an edge (§15: 'the bracket protects capital; it is not an edge'), so building it now would be engineering on noise. It stays ready: the supported magnitude results (event-day volatility, FX_H52 clustering, BoJ days about 1.7x a normal day's knee-jerk in FXE-3) are the inputs once any FX signal survives validation. |
| **5.8** | **FXE-8: second-source infrastructure and reproduction check, 2020 discovery data only (`scripts/fxe_8_second_source_check.py`; data in `data/second_source/`, downloaded with a generic client name).** (a) **HistData.com EURUSD 2020** (free; 60 duplicate timestamps dropped): its documented clock (fixed UTC-5) is wrong; New York local gives 1-minute return correlation 0.73 with large errors only in the US-vs-Europe DST gap weeks; **an EET broker-server clock minus 7 h gives correlation 1.000 and 0.00-pip differences at the 99th percentile → HistData is the same feed as Dukascopy, NOT an independent source.** (b) **FXCM public 1-minute bid/ask candles** (candledata.fxcorporate.com, UTC, no registration), EURUSD and USDJPY 2020, 52 weekly files each: aligned at shift 0 (±1 minute and ±1 hour all fail); bid closes differ by a median 0.1 pip (99th percentile 1.0 / 1.2 pips); return correlations 0.99 (1 min), 0.998 (15 min), 0.9997 (1 day); FXCM raw spreads 0.1 / 0.2 pips vs Dukascopy 0.3 (both tighter than retail; §16 cost defaults unchanged). **Reproduction: the FX_H49 gross 5-minute streak-reversal effect has the same sign and similar size on both sources (EURUSD +0.20 vs +0.16 bp, USDJPY +0.14 vs +0.12 bp).** Standing rule updated in §23 rule 2: FXCM is the second source. No edge claim. |
| **5.9** | **FXE-9: laggard catch-up in the dollar factor, medium frequency (owner: "go to fx for medium frequency trading"; pre-registered `reports/PREREG_FXE_9_LAGGARD_CATCHUP.md` with the counterparty block; `scripts/fxe_9_laggard_catchup.py`, output `reports/fxe_9_output.txt`; discovery 2020-23; synthetic 7-pair boundary passed).** Signal: the other six majors' USD-signed 5-minute move above the causal daily-99th-percentile threshold while the target moved ≤ 25% of it; trade the target in the dollar direction for 15 minutes at measured bid/ask with the minimum round trip. A first run was stopped before printing any result because its Python placebo loop was too slow; the trade and placebo calculations were vectorised (same rules) and the placebo raised to the pre-registered 1,000 draws. **EURUSD: 677 events (2.2 per active day), −0.77 pips net, gross mid −0.08, win 45%, one-sided p .96; halves −1.11 / −0.13; below the placebo 95th (−0.38). USDJPY: 2,470 events, −1.01 net, gross −0.17, p 1.00; halves −0.68 / −1.54; below the placebo 95th (−0.72). → FAIL, NULL.** Already-moved events: −1.38 / −0.61 net. A pair that lags the dollar move does not catch up within 15 minutes; the quote-staleness story is not supported at 1-minute resolution. V1 / V2 / V3 untouched. |
| **5.10** | **FXE-10: MNQ 1-minute shock → USDJPY / EURUSD over 15-30 minutes, with the pair still unmoved (pre-registered `reports/PREREG_FXE_10_EQUITY_SHOCK_FX.md` with the counterparty block; `scripts/fxe_10_equity_shock_fx.py`, output `reports/fxe_10_output.txt`; MNQ from the Databento cache, discovery 2020-23; boundary formula checked by hand).** 17,035 MNQ shock minutes (causal daily 99.5th-percentile threshold, median 13.4 bp); positive control (same-minute FX move in the risk direction): **EURUSD +1.54 pips (priced at once), USDJPY −0.12 (no minute link)**. Unmoved-pair trades in the risk direction: **USDJPY 15 / 30 min −0.83 / −0.73 pips net (2,544 / 2,152 trades); EURUSD −1.08 / −1.01 (2,269 / 1,948); win 42-45%; all one-sided p ≥ .999, Holm 1.0; negative in both halves and almost every year; all below the random-minute placebo 95th → 0/4 PASS, NULL.** Equity risk shocks are either priced in the same minute (EURUSD) or do not transmit at minute scale (USDJPY). V1 / V2 / V3 untouched. |
| **5.11** | **FXE-11: review of the FX medium-frequency hunt (`reports/FXE_MF_REVIEW_2026-11-12.md`).** FXE-9 (laggard catch-up) and FXE-10 (equity shock → FX) are both NULL and gross-negative, so the minimum round-trip cost assumption is not what hides an edge. With the earlier closed work (FX_H49, FXF-8, FXF-15/16/17, FXE-2): at 1-minute resolution and retail speed, cross-pair and cross-market information on EURUSD / USDJPY is priced within the same minute or not transmitted. Missing information: multi-pair tick and depth data (not owned), real broker fills (the demo record). Manufacturing check clean. No candidate. |
