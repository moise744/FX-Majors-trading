# Lessons learned (FX Information Research System, v6)

Read at every session start (RESEARCH_RULES.md §23). One line per lesson: what happened, and the standing check it created. Newest at the bottom of each section. Add a row whenever a study, bug or data problem teaches something.

## A. Research lessons (what the evidence taught us)

| # | Date | Lesson | Standing check |
|---|---|---|---|
| R1 | 2026-11-15 | FXI-1/2: scheduled US surprises do not explain big swings; 59% of swings have no scheduled trigger at all | Do not assume "big move = data release"; always test against matched quiet controls |
| R2 | 2026-11-15 | Central-bank decisions are the one scheduled effect that shows up (6.7% vs 1.1%) | Use decisions as a **positive control**: a new method that cannot find this effect is broken |
| R3 | 2026-11-18 | HV-CPI-v1 looked good (83% of 12) but failed to replicate on related releases | A small-n pass is a reason to replicate, never to adopt; check sister series before believing |
| R4 | 2026-11-18 | The published consensus is as accurate as public nowcasts: the market already uses them | An "edge" from public information must explain why the consensus missed it |
| R5 | 2026-11-18 | Most swings (about 85%) are slow grinds of about 10 hours, not jumps | Favour flow/positioning explanations over single-number shocks for big moves |
| R6 | 2026-11-18 | Weekly COT positioning does not predict swings or their direction | Weekly, 3-day-late data is too slow for intraday questions |
| R7 | 2026-11-19 | FXI-3 found "news before swings", but the forward version (FXI-6) failed: looking backwards from big events always finds some prior news | **Every pattern found by looking back from movements must be re-tested forwards, as a rule applied to all events, before it counts** (§18.3) |
| R8 | 2026-11-19 | Recent volatility predicts the next 2 hours strongly (coefficient 0.34-0.52); news volume adds 0-3% | Any volatility claim must beat the volatility-persistence baseline |
| R9 | 2026-11-19 | A one-shot V1 replication had only about 50% power | Estimate power before spending V1/V2; if too low, keep the set and find a higher-power design |
| R10 | 2026-11-19 | GDELT tone does not give direction (49%) | News "mood" from event coding is too coarse for direction |
| R11 | 2026-11-19 | FXI-7: policy-relevant Fed speeches raise USD volatility by about 15% in the hour (policy-specific), but direction from a word dictionary is weak | Speeches are a magnitude event like decisions; direction needs more cases or a better text measure |
| R13 | 2026-11-19 | The first effect to survive V1 is a magnitude effect of a scheduled-ish policy communication, not a direction signal | Central-bank communication timing is real information; direction from public text stays unproven |
| R14 | 2026-11-20 | The Fed-speech effect passed V2 but was smaller in 2025 (+3.7%) than before (+13-22%) | A pass is not a guarantee of persistence: track the effect size by year in the forward record before relying on it |
| R15 | 2026-11-20 | More volatility after Fed speeches did not make a breakout bracket pay (−1.4 to −2.2 pips): the extra movement goes both ways | A volatility effect without direction or continuation is a risk-management input, not a trade; test continuation before building a breakout |
| R16 | 2026-11-20 | The ECB result: a euro-specific index (against all 7 currencies) isolated the euro's own activity; tone gave a small, stable same-day direction association (ρ about 0.11) | Build the currency's own index before testing currency-specific news; dollar moves leak into every USD pair |
| R17 | 2026-11-20 | Dairy → NZD: a real public-information edge (+15 pips/event in 2015) decayed to nothing by 2021-2023; the remaining reaction moved inside the first minutes | Public, scheduled information gets priced faster over time; check the year-by-year trend and how much of the move happens before a realistic entry |
| R18 | 2026-11-21 | Gold reacts to US data surprises massively within 5 minutes (ρ −0.47) and not at all afterwards; the follow-the-news trade loses | Always split 'information matters' from 'information is still tradable after a realistic delay'; a positive control in the first minutes validates the data |
| R19 | 2026-11-21 | FOMC first-move continuation passed discovery on two instruments and two sources, then reversed on V1 (2022 strongly); it had already turned negative in 2020 | Look at the last 1-2 years of the discovery sample: a sign flip there is an early warning; a one-shot held-out test is the only real proof |
| R20 | 2026-11-21 | A fundamental filter improved a losing trend rule by +2.7%/yr, but the opposite filter did nearly as well: the gain was fewer trades, not information | Every filter test needs an 'opposite filter' or 'random filter with the same activity' control, or trading less masquerades as an edge |
| R21 | 2026-11-21 | A post-hoc pattern consistent in 6/6 years on two sources and fix-specific still failed on held-out years | Year-by-year consistency in one period is not persistence; only an untouched later period decides. Never trade a pattern on its discovery record alone |
| R22 | 2026-11-21 | A daily strategy with a Sharpe of about 0.4/yr needs about 20+ years of data to confirm; 11 years of history cannot prove or disprove it | For slow, modest effects, use the forward record as the judge and keep the held-out years for higher-power questions |
| R23 | 2026-11-21 | The owner's stop / trail / add-to-winners system produced the intended shape (14% wins, +5 R average win) but lost, and a coin-flip direction under the same rules did slightly better (FXI-34) | Money management changes the shape of results, not the expectation. Test any entry against a coin-flip direction under identical exits first; only an entry that beats the coin flip is worth exit engineering |
| R24 | 2026-11-21 | The pre-ECB euro strength passed one untouched period (2021-2023, p about .016, both sources) and then failed the next (2024-2025); the pre-FOMC USD weakness passed discovery and narrowly missed V1 | One held-out pass can be an era effect (here the hiking cycle). Post-hoc or mechanism-free patterns need two independent held-out passes; when the data runs out, the forward record decides, never a third look at history |
| R25 | 2026-11-21 | Several effects that were real in 2015-2020 vanished in 2021-2023 because the market became faster: the Treasury-auction USD/JPY follow-through (the first-3-minute reaction grew from ρ −0.37 to −0.60, nothing left after), news-shock follow, dairy, FOMC first move; FX trend following decayed after 2008 | An edge built on slow reaction to public information has a short life. Prefer non-profit-motivated flows (hedgers, central banks, index rules) and test the newest years first when choosing what to pursue |
| R26 | 2026-11-22 | The first FX/gold signal to survive held-out tests (the GLD premium) came from an ARBITRAGE CHANNEL: authorized participants must buy bullion after premiums; its mechanism was confirmed in separate data (creations follow premiums) | Look for mechanical arbitrage channels (ETF creations/redemptions, index replication, benchmark hedging) where someone MUST trade the underlying after an observable signal; test the channel itself (stage E) as well as the price |
| R27 | 2026-11-22 | The GLD → silver regression passed held-out (p .005), but the extreme-signal 5-day trade was about break-even after costs in 2015-2025 (good only in 2024-25) | A significant predictive slope is not a profitable trade: always report the tradable version (threshold, costs, financing) by period before calling a signal useful. Stops on a noisy multi-day signal destroy it (stop/trail −1.2%/trade) |
| M12 | 2026-11-21 | `J.T` on a DataFrame with a column named T returns the transpose | Always use `df["T"]` for a column named T (or avoid the name) |
| M13 | 2026-11-21 | A script copied from the previous study printed a test that was not in the new pre-registration (FXI-49's 5-day line) | Strip every inherited test from a copied script before running it; anything printed outside the pre-registration is post hoc and goes only to a one-shot held-out test |
| R12 | 2026-11-19 | FXI-7b replicated the speech-volatility effect on a disjoint sample (+22%); the low-content speeches in the same windows acted as a built-in control | A replication on new cases plus a 'same conditions, no cause' control is stronger than re-running the old sample with looser rules |

## B. Data-quality lessons (garbage in, garbage out)

| # | Date | Lesson | Standing check |
|---|---|---|---|
| D1 | 2026-11-14 | The owned BLS payroll file had 2 of 143 releases on the wrong date (ART-FX-1) | Cross-check every first-print series against a second vintage source (ALFRED) |
| D2 | 2026-11-15 | ONS version dates are replacement dates, and one pairing leaked a later value | Check every publication date against a plausibility window for that release type |
| D3 | 2026-11-15 | StatCan's early CPI releases were on Fridays; the employment-change parse was wrong | Spot-check parsed values against known official numbers (e.g. April 2020) before storing |
| D4 | 2026-11-18 | Browser-collected BoE dates were meeting days, not announcement days | Files from the owner or a browser are verified like any other source |
| D5 | 2026-11-18 | 9 "ECB texts" were navigation pages, not statements | Check text length and content, not just that a file exists |
| D6 | 2026-11-18 | The investing.com calendar had unofficial indices, night timestamps and conflicting duplicates (844 rows dropped) | Run `scripts/audit_data_quality.py` after any item-store rebuild; drop ambiguous rows rather than guess |
| D7 | 2026-11-18 | The audit flagged Philly Fed as a lookahead, but it is a current-month survey | Investigate every flag before "fixing" it; record false alarms too |
| D9 | 2026-11-20 | The owned calendar ends in 2024; a 2025 test needed the schedule rebuilt from official dates and rules | Rebuild missing reference data from official sources and **validate the rebuild on a year where the reference exists (and a second year not used for fixes)** before using it |
| D10 | 2026-11-20 | The calendar listed 'Fed Chair Powell Speaks' as a high-importance item, so the speech exclusion removed most Chair speeches by their own entry | Check that an exclusion list does not contain the events under study |
| D11 | 2026-11-20 | Archived copies of the ECB feed carried a pubDate of 00:00 for every item: a date dressed up as a timestamp | Before using a timestamp field, check its distribution of times of day; a constant time means date-only |
| D12 | 2026-11-20 | Gold showed about 5% frozen minutes every year; two-thirds were the daily 1-hour trading break, not bad data. The big jumps were real flash crashes | Before calling something a data error, check whether it is a known market feature (breaks, holidays, flash crashes) |
| D8 | 2026-11-19 | 828 GDELT files gave no rows; they are GDELT's own near-empty files (2017 outage), not our loss | Reconcile processed vs master list vs rows, and explain every gap |

## C. Method and code lessons

| # | Date | Lesson | Standing check |
|---|---|---|---|
| M1 | 2026-11-15 | Lee-Mykland jumps failed adequacy twice: FX 1-minute returns are far fatter-tailed than normal theory | Calibrate event thresholds against heavy tails; check event counts before using a detector |
| M2 | 2026-11-15 | Directional change splits the whole path, so "no-overlap" controls were impossible | Reason through the control design before drawing controls |
| M3 | 2026-11-18 | HV-CPI-v1 first matched a release with the wrong reference month | Assert the period mapping (reference = release month − 1) in code |
| M4 | 2026-11-19 | FXI-3's T4 ran on 0 cases: FXI-2 saved ids in the index column | When a test reports n = 0 or NaN, stop and inspect the join; assert expected non-empty joins |
| M5 | 2026-11-19 | Timezone-aware times turn into objects in numpy arithmetic | Use `.asi8` integer nanoseconds for time-distance arithmetic |
| M6 | 2026-11-19 | A boundary test using fixed UTC times crossed DST and changed the NY slot | Build time-of-day test data in the local time zone |
| M10 | 2026-11-20 | Twice my own hand arithmetic for a test case was wrong while the code was right | When a boundary test fails, recompute the expected value step by step before touching the code |
| M11 | 2026-11-21 | Two V1 sets were spent on effects whose last discovery years already had the wrong sign | Decay gate (§18.2): the last two discovery years must be non-negative in sum before a held-out test |
| M8 | 2026-11-19 | FXI-7's power statement assumed 150-200 speeches; the exclusion rule left 50 | **Before freezing, count how many cases survive every exclusion (counts only, no outcomes) and base the power on that number** |
| M9 | 2026-11-19 | A per-event rolling recomputation over 3 million minutes would have taken hours | Precompute rolling windows once per series; verify the fast path equals the slow one |
| M7 | 2026-11-19 | A shifted-zero simulation gave a false power of 0 (many paired differences are exactly 0) | Use a normal approximation or a proper resampling design for power with discrete data |

## D. Operations lessons

| # | Date | Lesson | Standing check |
|---|---|---|---|
| O1 | 2026-11-16 | Windows stops scheduled tasks on battery by default; failed sources were marked done | Task settings: run on battery, start when available; failures are retried, never marked done |
| O2 | 2026-11-17 | An offline run took about 18 minutes and blocked the next slot | Quick internet check first; write an `offline` run and exit |
| O3 | 2026-11-17 | Laptop shutdowns can cut files in half | Atomic writes (tmp + fsync + replace), tolerant JSONL reading, PID locks, resume from processed lists |
| O5 | 2026-11-19 | Generating a script from another script's text turned an escaped newline into a real one; shell-based replace then failed too | Generate code with explicit file edits (or `chr(92)`), and run `ast.parse` before executing |
| O4 | 2026-11-19 | A shell `\|\|` fallback silently started a second copy of a long job | Never chain a long job with `\|\|`; run it once and check the output |
