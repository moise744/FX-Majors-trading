# How professional FX participants use information (phase 1 note, 2026-11-14)

**Status:**
- Sections 1-4 are **engineering judgement and literature knowledge** (RESEARCH_RULES.md source hierarchy level 5-6): hypotheses to test, not findings.
- Section 5 is **this project's own evidence**.
- The search used for current desk practice is listed at the end. Literature references are from memory and are marked "to verify" until checked.

## 1. The calendar, consensus and surprise workflow (sell-side desks)

- Desk notes are built around a **calendar** listing each release with the consensus (survey median), the previous value, a "market-moving" rating, and the desk's own forecast where it differs. This is the format of MUFG's daily snapshot, for example.
- **The desk's own forecast matters mainly when it differs from consensus.** A note saying "our forecast is close to consensus, so little reaction is expected" is common (Continuum Economics example). This is the same logic as RESEARCH_RULES.md §10.3: a house view equal to the consensus carries no price information.
- **Surprise indices** summarise how recent data compare with consensus (Citi and Bloomberg; FXStreet's version measures surprises in standard deviations). Desks use them as a state ("US data keep beating expectations"), linking them to rate expectations and positioning. They warn that FX does not always follow the data in the short run.
- **Positioning conditions the reaction.** Desks report that FX is more sensitive to data when positioning is skewed (MUFG). Our positioning proxy is the weekly COT, which arrives late (§7.10).

**Implication:** the structure professionals use (calendar → consensus → own view → surprise → rates → FX, conditioned on positioning) is the same as our chain (§15). Our two possible advantages are the ones in §2.3 of RESEARCH_RULES.md: information arriving after the consensus is formed (stale consensus), and many small primary sources that are costly to combine.

## 2. What the academic literature says (to verify)

| Finding | Reference (to verify) | Meaning for us |
|---|---|---|
| Macro surprises (actual minus survey median) move FX within minutes; the reaction is asymmetric (bad news bigger) and depends on the state of the economy | Andersen, Bollerslev, Diebold and Vega (2003), "Micro effects of macro announcements" | Programme A, J. Consistent with our "priced within 60 s" result |
| Order flow explains much of daily FX changes; customer flow carries information that dealers learn from | Evans and Lyons (2002, 2005) | The order-flow link is real but our data cannot see it (DATA-LIMITED) |
| Surveys of FX dealers: fundamentals dominate their views only at long horizons; at intraday horizons they cite flows, technical trading and "bandwagon" effects | Cheung and Chinn (2001); Cheung, Chinn and Marsh (2004) | Many moves have no news cause (programme L) |
| Consensus forecasts are predictable from late information: forecasters anchor on the previous value and under-react | Campbell and Sharpe (2009); Gilbert (2011) on predictable surprises | Programme H (stale consensus) has a published basis, but it is a famous result: the staleness gate applies |
| Exchange rates are near a random walk relative to fundamentals at short horizons | Meese and Rogoff (1983); Rossi (2013) review | The direction from fundamentals alone is weak |
| Central-bank communication moves rate expectations beyond the decision (the "path" factor) | Gürkaynak, Sack and Swanson (2005) | Programme I |
| Pre-FOMC drift in equities | Lucca and Moench (2015) | Tested and null in FX here (FX_H31) |

## 3. The information professionals monitor that we cannot get free

- Bloomberg/Refinitiv consensus snapshots with timestamps (for every currency), and real-time newswires (Bloomberg, Reuters, MNI headlines about central-bank thinking).
- Bank flow data (customer flows), CLS settlement volumes, EBS/Matching order books.
- Options risk reversals and implied volatilities.
- Intraday government-bond futures (for minute-level "what moved first").

These are recorded as **DATA-LIMITED**. Our substitutes are named in RESEARCH_RULES.md §11 and in the Source Registry.

## 4. Where a small researcher can still be different

1. **Patience and breadth:** combining many small free primary sources (German state CPIs, Tokyo CPI, regional surveys, StatCan, ONS previous versions) into a house view, consistently, every day.
2. **Late information:** tracking what arrives after the consensus is polled.
3. **Slow horizons:** hours to days, where speed traders are not the competition.
4. **Honest bookkeeping:** the point-in-time archive and the movement catalogue with controls. These protect against the narrative errors that are common in published desk commentary.

## 5. This project's evidence that bears on it

- FXF-11/12: a public nowcast or claims-based anticipation hit the release-window direction 44% and 43.5% of the time.
- FXF-3: release information priced within about 60 seconds.
- FXF-8: an automated reaction inside the first minute loses.
- MNQ v23.58: the surprise against the nowcast explains the reaction.

These agree with section 2 of this note.

## Sources used for current desk practice (search 2026-11-14)

- [Societe Generale via FXStreet: markets focus on the US data](https://www.fxstreet.com/news/markets-focus-on-the-us-data-societe-generale-202407031013)
- [MUFG FX Daily Snapshot](https://www.mufgresearch.com/fx/fx-daily-snapshot-26-sep-2025)
- [Continuum Economics FX Daily Strategy](https://continuumeconomics.com/a/b33f3839/fx-daily-strategy-n-america-july-1st)
- [Nordea via FXStreet: US weakening data surprises](https://www.fxstreet.com/amp/news/us-weakening-data-surprises-on-the-cards-nordea-markets-201805181348)
- [FXStreet surprise index note](https://www.fxstreet.com/analysis/us-gdp-preview-expect-a-disappointment-to-down-the-dollar-fxstreet-surprise-index-201908271025)
- [ECB Real-Time Database information](https://data.ecb.europa.eu/data/datasets/RTD/data-information)
