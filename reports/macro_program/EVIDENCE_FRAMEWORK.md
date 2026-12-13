# Evidence Framework — Ledger Schema, Timestamp/Vintage Discipline, Evidence-Quality Classification, Macro-State-History Schema

Per `RESEARCH_RULES.md` §0.6.8, §0.6.9, §0.6.11, §0.6.19, §0.6.22.

## 1. The evidence ledger

**Purpose**: a chronological, append-only, per-currency record of every individual piece of information used anywhere in this program, built BEFORE any attempt to convert it into a currency-strength assessment (§0.6.9's own explicit ordering: build the evidence record first, decide whether it's accumulating consistently second). Lives at `evidence_ledger.csv` in this same directory (currently a schema-only starter file, zero data rows).

**Schema** (one row per evidence item):

| Column | Type | Description |
|---|---|---|
| `entry_id` | string | Unique identifier for this evidence row (e.g. `EV-2026-09-13-001`). |
| `pub_date` | date (YYYY-MM-DD) | The date the information was actually published/said/released. |
| `pub_time` | time (HH:MM:SS) | The exact publication time, in the source's own local convention where known. |
| `pub_timezone` | string | IANA timezone name (e.g. `America/New_York`, `Europe/London`) — never a bare UTC-offset number, per this program's own existing DST caution (mirrored from RESEARCH_RULES.md §54). |
| `currency` | string | The currency this item bears on (USD/EUR/GBP/JPY/CHF/CAD/AUD/NZD). Use a second row if one item genuinely bears on two currencies independently — never force one row to carry two currencies' worth of interpretation. |
| `economic_variable` | string | The specific variable this bears on (e.g. `labor_market`, `inflation`, `growth`, `policy_expectations`, `risk_sentiment`, `commodity`, `geopolitical`) — align with the categories in `CURRENCY_MAPS.md` where possible. |
| `source_name` | string | The specific named source (e.g. `BLS`, `Reuters`, a named individual on X). |
| `source_tier` | integer (1-4) | Per `SOURCE_REGISTRY.md`'s own tier definitions. |
| `source_url_or_reference` | string | A concrete, checkable reference to the item — a URL, a document citation, or (for a live spoken statement) enough detail to identify it uniquely. |
| `raw_information` | string | The original information itself, stated plainly, not yet interpreted. |
| `interpretation` | string | This program's own interpretation of what it means (kept explicitly separate from `raw_information`, so a later re-interpretation never silently overwrites what was actually said/published). |
| `directional_lean` | string | `positive` / `negative` / `neutral` / `ambiguous` for the named `currency`, per §0.6.4's own four-layer discipline — state which of the four layers (economic direction / surprise direction / policy implication / currency implication) this lean actually refers to if there is any risk of ambiguity. |
| `policy_implication` | string | `hawkish` / `dovish` / `neutral` / `not applicable` — kept as its own field, distinct from `directional_lean`, per §0.6.4's own explicit warning against collapsing these layers. |
| `evidence_quality` | string | One of: `high_value` / `medium_value` / `low_value` / `redundant` / `unverified` / `opinion` — per §0.6.11 below. |
| `is_new_information` | boolean | Whether this item constitutes genuinely new information, or is repackaging/reacting to an item already logged (§0.6.11) — if `false`, `duplicate_of_entry_id` should point at the original. |
| `duplicate_of_entry_id` | string, nullable | See above. |
| `known_before_target_date` | date, nullable | If this evidence item is being used to reconstruct a specific historical decision point (Phase 2, §0.6.22), the exact date being reconstructed — used to enforce that only items with `pub_date`/`pub_time` strictly before this were actually used. |
| `vintage_note` | string, nullable | If this item is a value later subject to revision (e.g. an economic-data print), note explicitly which vintage this row records — "as originally released on `pub_date`" is the default and required assumption unless stated otherwise (§0.6.8/§0.6.22). |
| `logged_by_date` | date | The date this row was actually entered into the ledger (may differ from `pub_date` if entered retrospectively — kept separate so a retrospective backfill is never mistaken for a real-time observation). |

## 2. Timestamp, publication-lag, and vintage-data discipline (§0.6.8, §0.6.22)

**The non-negotiable rule**: never use information in any test or assessment of a historical decision point that was not genuinely knowable, in the form it actually existed, at that instant. This has three distinct failure modes, each requiring its own specific safeguard:

1. **Publication-lag failure** — using a report's own "as-of" or "reference" date instead of its actual publish date/time (the exact failure mode this program's own FX_H27/FX_H28 CFTC-COT screens already guard against explicitly, via a disclosed, conservative `effective_date` buffer). Every row in the evidence ledger must carry the ACTUAL publication instant in `pub_date`/`pub_time`/`pub_timezone`, never the report's own internal reference period.
2. **Revision/vintage failure** — using a value that was later revised, as if it were known in its final form at the time. Every row for a revisable series must state its own `vintage_note` explicitly. Where a genuine as-released/vintage-data source is not available for a given series (currently the case for every series in `RELEASE_MAPS.md`, per `SOURCE_REGISTRY.md`'s own disclosed gap), any historical reconstruction using the latest-available (possibly revised) figure instead must disclose this substitution explicitly in the relevant research write-up, per RESEARCH_RULES.md §0.5.5's own no-fabrication rule — never silently presented as equivalent to a genuine vintage series.
3. **Hindsight/backfill failure** — entering a ledger row today that describes a past date's own state using knowledge only available today (e.g. a modern retrospective article explaining "what really drove" a past FX move). The `logged_by_date` field exists specifically to make this failure mode auditable: any row whose `logged_by_date` is materially later than its own `pub_date` must be scrutinized for whether its own `raw_information`/`interpretation` content could only have been known with the benefit of hindsight, before being used in any Phase 2 historical reconstruction (§0.6.22).

## 3. Evidence-quality classification (§0.6.11)

Every ledger row's own `evidence_quality` field must be one of exactly six values:

- **`high_value`** — historically useful and reliable, once actually tested (§0.6.20/§0.6.21) — not assignable to a brand-new, never-tested information type on first use; a new source starts at `medium_value` or `unverified` until it has earned this label through actual out-of-sample testing.
- **`medium_value`** — plausibly useful, economically well-motivated, not yet confirmed by testing.
- **`low_value`** — tested and found weak/noisy, kept in the ledger for completeness (per RESEARCH_RULES.md §71's own "null results are valuable, never delete" discipline) rather than discarded.
- **`redundant`** — substantively the same underlying fact as an already-logged item (e.g. five outlets reporting one underlying release) — always paired with `is_new_information = false` and a `duplicate_of_entry_id` pointer; never counted as independent evidence when accumulating a currency's own state.
- **`unverified`** — a claim not yet independently confirmed against a Tier 1 source; usable as a discovery pointer (§0.6.7's own Tier 4 discipline) but not yet weighted as evidence.
- **`opinion`** — a person's own interpretation or forecast, not itself a fact; retained as context, never counted as independent evidence.

## 4. Macro-state history

**Purpose**: a per-currency, dated time series of this program's own assessed macro state, built from the evidence ledger (§0.6.19). Lives at `macro_state_history.csv` in this same directory (currently a schema-only starter file).

**Schema** (one row per currency per assessment date):

| Column | Type | Description |
|---|---|---|
| `assessment_date` | date | The date this state assessment is FOR (never later than `logged_by_date` below — no backfilling a past date's own state using later knowledge). |
| `currency` | string | USD/EUR/GBP/JPY/CHF/CAD/AUD/NZD. |
| `overall_state_label` | string | An illustrative confidence-progression label per §0.6.10 (e.g. `neutral` / `mildly_positive` / `positive` / `strongly_positive` / `mildly_negative` / `negative` / `strongly_negative` / `uncertain_mixed`) — treated as a hypothesis about the right representation, itself subject to revision once tested (§0.6.10's own explicit caution against forcing these labels prematurely). |
| `labor_market_lean` | string | Per-category sub-lean, mirroring `CURRENCY_MAPS.md`'s own category structure — repeat one column per category actually in active use for that currency (labor market, inflation, growth, policy expectations, risk sentiment, commodity, geopolitical) rather than forcing every currency into an identical fixed category set. |
| `inflation_lean` | string | See above. |
| `growth_lean` | string | See above. |
| `policy_expectation_lean` | string | `hawkish_shifting` / `dovish_shifting` / `stable` / `uncertain`. |
| `risk_sentiment_lean` | string | Only populated where §0.6.14's own risk-sentiment framework has actually been tested and found to add value for this currency — left blank/`not_yet_tested` otherwise, never filled in speculatively. |
| `commodity_lean` | string | Only populated for currencies with a tested commodity relationship (`RISK_SENTIMENT_AND_COMMODITY_FRAMEWORK.md`) — `not_applicable` for currencies with no candidate relationship (e.g. GBP), `not_yet_tested` for those with an untested candidate. |
| `what_changed_since_prior` | string | A short, specific note on what new evidence caused any change from the immediately preceding `assessment_date` row for this currency — required whenever `overall_state_label` changes, per §0.6.17's own "what changed today" daily-workflow requirement. |
| `supporting_entry_ids` | string | Semicolon-separated list of `evidence_ledger.csv` `entry_id` values that support this assessment — makes every state assessment traceable back to its own underlying evidence, never a bare assertion. |
| `logged_by_date` | date | The date this row was actually entered — kept separate from `assessment_date` for the same hindsight-auditability reason as the evidence ledger's own identical field. |

## 5. How the two files work together

The evidence ledger is the raw, append-only fact record. The macro-state history is a derived, periodically-recomputed summary that always cites back to specific ledger rows via `supporting_entry_ids`. Never write a macro-state-history row without at least one supporting evidence-ledger row (an assessment with no cited evidence is not a state assessment, it is an unsupported guess) — the one disclosed exception is an explicit `carried_forward_no_new_evidence` note in `what_changed_since_prior`, used when a currency's own state is unchanged because no new evidence arrived, not because evidence was ignored.

**Operational lesson, caught and fixed 2026-09-15**: `evidence_ledger.csv` is genuinely append-only — every new item gets its own row, always. `macro_state_history.csv` is NOT append-only in the same sense — its own schema is "one row per currency per `assessment_date`" (§4 above), so when new evidence arrives LATER THE SAME DAY and changes an already-logged assessment for that day, the correct action is to REPLACE that day's own existing row for that currency, never append a second row for the same `(assessment_date, currency)` pair. A same-day multi-update workflow (three separate research passes in one day, each surfacing new evidence) produced exactly this duplicate-key violation once in practice — caught by an explicit row-count check before/after a deduplication pass, fixed by keeping only the latest (most complete) row per `(assessment_date, currency)` key and discarding the earlier same-day version. Any future script appending to `macro_state_history.csv` should check for an existing same-day row for that currency first and overwrite it, rather than blindly appending.
