# Phase B Pre-Registration — Tokyo/Asian Session Drift (EUR/USD, GBP/USD)

**Pre-registered in full before this test is run or any development/validation-split result is seen.** Direct continuation of the Phase A baseline (`reports/phase_a_baseline/PHASE_A_BASELINE_RESULTS.md`), which surfaced this candidate as a purely descriptive, undivided-sample observation — this document freezes the exact test that will be run against a genuine chronological split, per RESEARCH_RULES.md §0.7.1 (conditional edge) / §0.7.3 (Phase B: pre-registered families, no optimization after seeing results) / §58 (Discovery vs. Validation).

## 1. The candidate, stated precisely

During the Tokyo/Asian session (`engine.features.sessions.session_label`, the project's own standing definition — local Tokyo wall-clock 00:00-08:59, a stated engineering-judgment boundary per §108, not itself re-derived here), EUR/USD and GBP/USD both show a genuine upward drift (USD weakening) that strengthens with horizon, on the full undivided 2015-2025 sample: win rate 48.3%→51.7%→54.8% (EUR/USD) and 49.5%→52.6%→56.2% (GBP/USD) across 5/15/60-minute horizons, with an elevated MFE/MAE ratio (1.11-1.16) at every horizon on both pairs, in contrast to London/New York/off-hours, none of which show a comparable pattern.

## 2. Mechanism — named before testing, per §45 (name the loser)

**Stated as a reasonable hypothesis, not an established fact.** Three non-exclusive candidate explanations: (1) Asian-session FX liquidity is the thinnest of the three major sessions, and thin liquidity can amplify the price impact of routine flow; (2) Asian exporters and central banks are documented to conduct periodic USD-conversion operations during Asian hours, a structural (not information-driven) USD-selling flow that would show up as exactly this kind of session-specific drift; (3) major USD-moving scheduled US economic releases occur almost exclusively during the New York session (and to a lesser extent London), so the Tokyo session is structurally the "quietest" in terms of fresh USD-specific information, making any residual drift from the prior NY session's own close more likely to persist uninterrupted rather than being reset by new information. **Named loser candidates**: a market-maker or thin-liquidity participant caught flat-footed by routine, non-informational Asian-session USD-selling flow, or a participant who mechanically fades the drift attempting a session-open reversion that does not, on average, materialize.

## 3. Construction — frozen exactly as computed in Phase A, no changes

Reuses `scripts/phase_a_baseline_eurusd_gbpusd.py`'s own `resample_5m`/`forward_excursions`/`session_label` logic verbatim (5-minute bars from the 1-minute Dukascopy corpus, flat bars dropped). Event population: every 5-minute bar whose timestamp falls in the Tokyo session. Target: forward return at the primary horizon (below), MFE/MAE (favorable/adverse excursion for a hypothetical long), and the bar's own real spread.

## 4. Horizons — one primary, one secondary, both reported regardless of outcome

**Primary: 60 minutes.** Pre-specified as primary because it was Phase A's own strongest, most economically material, and most consistent cell across both pairs — not selected after seeing any split result (no split has been computed yet at the time this document is written). **Secondary: 15 minutes**, reported alongside for context, not used to rescue a primary-horizon miss. The 5-minute cell is explicitly NOT carried into Phase B — Phase A's own full-sample 5m cells showed a known bid/ask-bounce-scale artifact (sub-basis-point, inconsistent sign across pairs at that horizon in the full-sample context), and testing it further here would not be a genuine, economically material candidate per §0.7.2's own expectancy-first standard.

## 5. Split — chronological, matching §108's own standing convention

**Development: 2015-01-01 to 2020-12-31 (6 years). Validation: 2021-01-01 to 2025-12-31 (5 years).** The most recent block is validation, per this project's own standing sample-period convention (§108). This is a genuinely fresh split — Phase A's own "first half / second half" stability check was computed on the pooled `all`-session data, not broken out by Tokyo session, so no dev/validation-split result for this specific candidate has been seen by anyone before this test is run.

## 6. Pass criteria — stated in advance

**Two-gate standard, per this program's own standing discipline (§58/§66)**: both the development and validation blocks must show the same-signed (positive/USD-weakening) result at the primary (60-minute) horizon, and the win-rate and mean-return tests should be individually significant (p<0.05, block-bootstrap) in both blocks for the strongest possible read; a same-sign-but-not-independently-significant validation result is reported honestly as a weaker, MARGINAL-tier outcome (§105), not silently upgraded. **Net-of-cost check included in this same pass, not deferred**: mean return net of the corpus's own real spread, in both blocks, at the primary horizon — per §0.7.2's own standing instruction to compute the full expectancy picture (E[R] net of cost, MFE, MAE) before treating raw directional significance as sufficient. **If the pattern reverses sign, disappears, or the MFE/MAE ratio collapses to parity in validation, this is reported as a clean, honest non-replication — exactly the same "real dev effect, fails validation" shape this program's own sibling projects have repeatedly documented, and equally reportable.**

## 7. What will NOT be done, regardless of outcome

No re-definition of the Tokyo session boundary after seeing a result. No horizon added or substituted after seeing which one "worked." No sub-session slicing (e.g. "first half of Tokyo only") introduced post-hoc to rescue a weak or null split result — any such refinement, if independently motivated, becomes a new, separately pre-registered candidate, never a silent revision of this one. No currency pair added or dropped after seeing which one looks better.
