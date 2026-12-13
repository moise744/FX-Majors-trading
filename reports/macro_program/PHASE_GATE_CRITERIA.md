# Phase-Gate Criteria and Classification Taxonomy

Per `RESEARCH_RULES.md` §0.6.20/§0.6.21. Restates the phase gates in concrete, checkable terms specific to this program's own files and data. No phase may be entered until every criterion of the previous phase is met and explicitly recorded as met, with the supporting evidence cited — this is not a formality, given this program's own unusually large combinatorial space (§0.6.27).

## Phase 1 → Phase 2 gate

All of the following must be true, and each must be demonstrated with a specific, cited result (not asserted):

1. **The blueprint files in this directory exist and are populated with real content** (not merely schema/design) — `CURRENCY_MAPS.md`, `RELEASE_MAPS.md`, and `SOURCE_REGISTRY.md` are complete as of this writing (2026-09-13); `evidence_ledger.csv` and `macro_state_history.csv` currently hold ZERO data rows and must be populated with a genuine, sustained run of daily entries before this criterion is met.
2. **Information can be gathered reliably** — demonstrated by a sustained period (a specific minimum run length should be set once daily collection actually begins, not retroactively rationalized after the fact) of daily workflow reports (`DAILY_WORKFLOW_TEMPLATE.md`) actually completed, not merely a template existing.
3. **Information is timestamped and vintage-controlled** — every `evidence_ledger.csv` row has non-null `pub_date`/`pub_time`/`pub_timezone`, and every revisable-series row has an explicit `vintage_note` (`EVIDENCE_FRAMEWORK.md` §2).
4. **The evidence can be organized into the ledger** — a nonzero, growing `evidence_ledger.csv` with entries spanning multiple currencies and multiple `economic_variable` categories.
5. **The framework distinguishes strong/weak/uncertain conditions in practice** — `macro_state_history.csv` shows genuine variation across currencies and over time, not a constant or trivially-repeating state.
6. **The framework updates dynamically day to day** — `what_changed_since_prior` is populated with specific, evidence-cited reasons whenever a state changes, and states are NOT changed without a corresponding new `evidence_ledger.csv` entry (the one disclosed exception: `carried_forward_no_new_evidence`).
7. **The framework beats a naive consensus-only baseline** (§0.6.21) — computed explicitly: for a defined set of historical releases, compare classification accuracy of (a) consensus-only ("assume the release matches consensus, i.e. no view") against (b) this program's own evidence-augmented assessment, using the same accuracy/calibration measures on the same release set. **This is the single specific test that decides whether Phase 1 has added genuine value** — a positive-sounding evidence ledger with no measured improvement over (a) does not pass this gate.
8. **The framework does not depend on hindsight** — spot-checked by picking a sample of `macro_state_history.csv` rows and verifying every cited `evidence_ledger.csv` entry's own `pub_date`/`pub_time` genuinely precedes the `assessment_date`, and that no entry's own `logged_by_date` suggests a hindsight backfill (`EVIDENCE_FRAMEWORK.md` §2's own failure-mode 3).
9. **The framework has been checked against genuinely out-of-sample historical periods** — a chronological split (mirroring this program's own existing dev/validation convention elsewhere), not only the period the framework was originally designed against.

## Phase 2 → Phase 3 gate

All of the following, each demonstrated, not asserted:

1. **(2a) The macro information genuinely predicts FX direction beyond the consensus baseline** — the same comparison as Phase 1's own criterion 7, but now measured against actual realized FX returns around the release, not merely against the release outcome itself.
2. **(2b) The point at which the market begins pricing the evidence is identified** — a specific pre-event window (or explicit "not detectable" finding) has been established via the outcome-taxonomy at RESEARCH_RULES.md §0.6.20(2b) (A: no reaction / B: immediate full reaction / C: gradual pre-event adjustment / D: price leads the evidence / E: price moves opposite to the evidence) — for whichever currency/release combination is being tested, state explicitly which of A-E was found, and why.
3. **The most responsive currencies/pairs are identified** — not every currency or pair needs to show the effect; state explicitly which do and which do not, and treat a "does not work here" result as a genuine, valuable finding (RESEARCH_RULES.md §71), not a gap to paper over.
4. **Relevant regimes (if any) are identified** — e.g. does the effect only appear in high-volatility periods, or only for certain release types — tested explicitly, not assumed.
5. **The effect survives realistic transaction costs** — per RESEARCH_RULES.md §52-§53/§0.6.25's own release-time-specific cost sharpening.
6. **The effect is stable across genuinely independent historical periods** — replication, not merely a single dev/validation split (RESEARCH_RULES.md §66-§68).

## Classification taxonomy (reused from RESEARCH_RULES.md §105, not extended)

This program uses the identical seven-way classification already established for the rest of this project — no new label is introduced unless a genuine, demonstrated need arises (mirroring how §0.5.9 added REJECTED FOR ECONOMICS only after such a need was actually identified, never speculatively):

- **SUPPORTED** — survives the full Phase 1→2→3 gate sequence with realistic costs and replication.
- **PROMISING/EXPLORATORY** — clears Phase 1 and shows a genuine, if not yet fully two-gate-validated, Phase 2 result.
- **MARGINAL** — some real evidence, insufficient to clear a phase gate cleanly.
- **NULL** — no meaningful evidence found for a specific currency/release/indicator combination, honestly reported (RESEARCH_RULES.md §71).
- **REJECTED** — evidence actively contradicts the proposed mechanism/direction.
- **REJECTED FOR ECONOMICS** — a genuine, statistically real effect with no identifiable mechanism after deliberate effort (RESEARCH_RULES.md §0.5.9).
- **BLOCKED** — cannot be reliably tested given current data/infrastructure limitations (the FX_H32/EPU precedent — a genuine power/data limitation, not a weak-evidence NULL).
- **ARTIFACT** — the original result traces to a methodological or data problem (the FX_H33/DGS2 precedent).

A specific finding under this program (e.g. "does ADP genuinely lead NFP" or "does Tokyo CPI genuinely lead national Japan CPI") receives its own classification via this taxonomy, recorded in `reports/RESEARCH_LEDGER.md` alongside every other hypothesis this project has ever tested — this program's own findings are NOT recorded in a separate ledger; they use the same ledger, the same hypothesis-ID convention (continuing the FX_H-numbering, or a clearly-labeled sub-series if warranted once real testing begins), and the same reopening policy (RESEARCH_RULES.md §109).
