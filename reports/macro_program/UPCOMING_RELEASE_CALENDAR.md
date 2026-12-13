# Upcoming Release Calendar

**Governed by RESEARCH_RULES.md §0.6.32.** A living, comprehensive calendar of important upcoming economic and policy releases across all eight tracked currencies (USD, EUR, GBP, JPY, CHF, CAD, AUD, NZD) — CPI, PPI, employment/NFP, unemployment, wages, GDP, retail sales, PMI/ISM, central-bank decisions, and any other release type discovered to materially move a currency's own state. Checked and refreshed on every research pass. This is the operational "when" — see `RELEASE_MAPS.md` for the "what/why" of each release type.

**Rolling window convention**: entries within ~14 days are kept with full detail; entries further out are kept as placeholders and filled in as they enter the window. Dates/times are as last confirmed via primary source — always re-verify close to the event, given this program's own repeated experience with generated-summary date confusion (RESEARCH_RULES.md §0.6.7, lesson #6/#7 of the standing methodological lessons in the topic memory file).

---

## Immediate window (as of 2026-09-16)

| Currency | Release | Scheduled | Status as of last check | Notes |
|---|---|---|---|---|
| USD | FOMC rate decision + press conference | 2026-09-16, 2:00pm ET (press conf. 2:30pm ET) | **CONFIRMED — hiked 25bp to 3.75%-4.00%, 12-0, verified via `federalreserve.gov` (monetary20260916a.htm).** Moved to "recently resolved" below. | This was the THIRD "Fed already hiked" claim investigated today — the first two were correctly rejected as false positives; this third one confirmed real upon direct primary-source verification. Third `EVENT_VALIDATION_LEDGER.csv` entry (VAL-003) — a MATCH. |
| USD | August retail sales | 2026-09-16, 8:30am ET | **CONFIRMED — +1.2% MoM, beating ~+0.8% consensus.** Moved to "recently resolved" below. | Second real entry in `EVENT_VALIDATION_LEDGER.csv` (VAL-002) — an honest "insufficient evidence, no call made" case |
| GBP | August CPI | 2026-09-16, 7:00am London | **CONFIRMED — 3.1% YoY, exactly matching consensus.** Moved to "recently resolved" below. | First real entry in `EVENT_VALIDATION_LEDGER.csv` (VAL-001) |
| GBP | BoE rate decision + MPC minutes | 2026-09-17, 12:00pm London | **CONFIRMED — held at 3.75%, 6-3 vote, inflation projected above 4% next year, gilt-sales pause/halt announced.** Moved to "recently resolved" below. | Fifth `EVENT_VALIDATION_LEDGER.csv` entry (VAL-005) — a MATCH. Market reaction (GBP -0.1%, gilt yields down) logged separately, diverging from the hawkish-leaning policy signal itself — a live macro-vs-market-reaction case. |
| JPY | BOJ rate decision | 2026-09-18, published 11:54 JST | **CONFIRMED — hiked 25bp to 1.25%, vote 7-2 (dissenters Asada, Sato), effective Sept 24.** Moved to "recently resolved" below. | Sixth `EVENT_VALIDATION_LEDGER.csv` entry (VAL-006) — a MATCH. Market reaction (yen weakened 0.45%, JGB 10yr yield fell 4.9bp) logged separately, diverging from the hawkish decision itself — a fourth live macro-vs-market-reaction case this cycle. |
| NZD | Q2 2026 GDP | 2026-09-17 (Stats NZ) | **CONFIRMED — +0.2% QoQ (beat +0.1% consensus), 2.6% YoY (beat 2.3%).** Moved to "recently resolved" below. | *** THE LAST CELL OF THE ORIGINAL 48-CELL MATRIX IS NOW FILLED. *** Fourth `EVENT_VALIDATION_LEDGER.csv` entry (VAL-004) — a qualified MATCH, outcome fell within the already-logged forecast range. |
| GBP | Official ONS August retail sales | 2026-09-18 | **CONFIRMED — volumes rose +0.5% MoM, a genuine surprise beat vs. the Reuters consensus of a -0.2% fall.** Moved to "recently resolved" below. | Supersedes the earlier private BRC Retail Sales Monitor proxy (EV-2026-09-16-002, a different, not-directly-comparable value-growth metric) |
| CHF | SNB rate decision | **2026-09-24, CONFIRMED via decisive internal-consistency check** (both already-confirmed 2026 SNB quarterly assessments — Mar 19, Jun 18 — fell on Thursdays; Sept 24 is a Thursday, the competing "Sept 25" figure recurring in some secondary sources is a Friday) | Not yet confirmed — market now pricing a concrete ~97% chance of hold at 0%, independently corroborated by a second, dated Reuters poll (40/41 economists, Sept 17-22, EV-2026-09-19-001) | SNB expected to hold at 0% through 2026 per sitting Chairman Martin Schlegel's own commentary; `REL-SNB-2026-09-24` appended to `PRE_RELEASE_ANTICIPATION_LOG.csv` alongside (not replacing) the earlier `REL-SNB-2026-09-25` row, per the log's own append-only discipline |
| EUR / GBP / USD | Flash (preliminary) PMI — manufacturing & services, September 2026 | **2026-09-23 (Wednesday)** — pulled into the immediate window this pass, now within ~14 days | Not yet released as of this check | First flagged 2026-09-19 as "no September flash PMI published yet" (August was the most recent data then available); newly confirmed for Sept 23 via a general calendar search (LiteFinance weekly economic-calendar preview), not yet independently primary-source-verified — re-verify closer to the date per this file's own standing lesson (RESEARCH_RULES.md §0.6.7) before treating any pre-release figure as confirmed |

## Recently resolved (already confirmed, for continuity/context — not re-anticipated)

| Currency | Release | Date | Outcome |
|---|---|---|---|
| NZD | RBNZ rate decision | 2026-09-02 | Hiked to 2.75% — confirmed, but happened BEFORE this program's own tracking window began (2026-09-13), so this is background context, not a genuinely anticipated-then-validated case (see RESEARCH_RULES.md §0.6.38's own RBNZ discussion) |
| EUR | ECB rate decision | 2026-09-10 | Hiked — same caveat as RBNZ above, predates this program's own tracking window |
| CAD | BoC rate decision | 2026-09-02 | Held at 2.25% |
| CAD | Q2 2026 GDP (income/expenditure) | 2026-08-28 | Real GDP +0.8% QoQ, rebounding from Q1's surprise contraction — same pre-tracking-window-background caveat as RBNZ/ECB above; corrects a stale calendar placeholder that had wrongly shown this as still upcoming (EV-2026-09-19-004) |
| CAD | August CPI | 2026-09-14 | Headline steady at 3.0% YoY; core (median/trim) flat at 2.0% |
| GBP | August CPI | 2026-09-16, 7:00am London | 3.1% YoY (up from 2.9%), exactly matching consensus — first `EVENT_VALIDATION_LEDGER.csv` entry (VAL-001), see below |
| NZD | Q2 2026 GDP | 2026-09-17 | +0.2% QoQ (beat +0.1% consensus), 2.6% YoY (beat 2.3%) — fourth `EVENT_VALIDATION_LEDGER.csv` entry (VAL-004), completes the 48-cell state matrix |
| GBP | BoE rate decision | 2026-09-17, 12:00pm London | Held at 3.75% (6-3 vote), inflation projected above 4% next year, gilt-sales pause/halt announced — fifth `EVENT_VALIDATION_LEDGER.csv` entry (VAL-005), a MATCH |
| USD | August retail sales | 2026-09-16, 8:30am ET | +1.2% MoM, beating ~+0.8% consensus, control group +1.4% — second `EVENT_VALIDATION_LEDGER.csv` entry (VAL-002, an honest "insufficient evidence" case) |
| USD | **FOMC rate decision** | 2026-09-16, 2:00pm ET | **Hiked 25bp to 3.75%-4.00%, 12-0 unanimous** — verified directly on federalreserve.gov after two false-positive claims earlier the same day were correctly rejected. Third `EVENT_VALIDATION_LEDGER.csv` entry (VAL-003) — a MATCH, the program's first successful anticipation of a genuinely major decision. |
| JPY | **BOJ rate decision** | 2026-09-18, published 11:54 JST | **Hiked 25bp to 1.25%, vote 7-2 (dissenters Asada, Sato), effective Sept 24** — verified directly via a primary-source PDF read (`k260918a.pdf`), corroborated by CNBC. Sixth `EVENT_VALIDATION_LEDGER.csv` entry (VAL-006) — a MATCH. This closes out the last of the four originally-tracked headline central-bank decisions (FOMC, BoE, BOJ now all confirmed; only SNB, Sept 24, remains). |
| GBP | Official ONS August retail sales | 2026-09-18 | Volumes rose +0.5% MoM, a genuine surprise beat vs. Reuters consensus of -0.2% — reinforces the already-building hawkish-leaning GBP picture (EV-2026-09-19-003) |

## Further out (placeholders, to be filled in as they enter the ~14-day window)

- USD: next FOMC meeting (post-September) — date not yet confirmed this pass
- EUR: next ECB meeting — date not yet confirmed this pass
- **AUD: RBA rate decision, 2026-09-29** — confirmed calendar date. Bank forecasts, updated 2026-09-19: the September camp has grown from NAB alone to FOUR major banks (NAB, Deutsche Bank, UBS, Morgan Stanley) expecting a 25bp hike to 4.60%; ANZ/CBA/Westpac still favor November (Westpac reversed its own earlier no-hike call on 2026-09-08, EV-2026-09-16-011). Market pricing now explicitly quantified at 72-82% odds of a Sept 29 hike (two independent tools, EV-2026-09-19-002). Driver: July 2026 inflation 3.5% headline / 3.6% trimmed mean, both above target. All banks still agree a hike is coming before year-end; timing (Sept 29 vs. November) remains the only disagreement, now tilting more toward Sept 29 than at the last check.
- JPY: next BOJ meeting (post-September) — not yet in window
- **CAD: Payroll employment, earnings and hours (SEPH) for July, 2026-09-24** — newly added to the window this pass
- CAD Q2 2026 GDP income/expenditure — **CORRECTED (2026-09-19): this placeholder was stale.** The data was actually released 2026-08-28 (real GDP +0.8% QoQ, rebounding from Q1's contraction) — predates this program's own tracking window, moved to "recently resolved" below with the same pre-window-background caveat already applied to RBNZ/ECB.
- Various: monthly CPI/employment/PMI releases for all 8 currencies beyond the immediate window — to be added as they enter the rolling window

---

**Maintenance note**: update this file every research pass per RESEARCH_RULES.md §0.6.32 — move resolved releases to the "recently resolved" section (and populate a matching `PRE_RELEASE_ANTICIPATION_LOG.csv` freeze + `EVENT_VALIDATION_LEDGER.csv` entry once genuinely confirmed), and pull new releases into the immediate window as they approach. Last updated: 2026-09-20 (Day 8, 2nd same-day pass — ECB/BoE checks both confirmed as already-logged duplicates, not re-logged; Sept 23 flash PMI pulled into the immediate window).
