# FX_H49 Stage 2 — Passive (Limit-Order) Execution Cost Sensitivity

**Pre-registered before this analysis is run.** Explicitly Stage 2 execution engineering (RESEARCH_RULES.md §16/§78/§II.9-equivalent) on an ALREADY-VALIDATED Stage 1 mechanism (FX_H49, intraday streak reversal — the cleanest two-gate pass this program has produced, existence confirmed decisively on every metric, cost-rejected only by an ORDINARY magnitude/power limitation, not a structurally endogenous one). This is explicitly NOT a new hypothesis search and NOT a re-test of whether the mechanism exists — that is settled. The question is narrower and purely about execution: does a more realistic cost assumption for how a FADE/REVERSAL trade would actually be entered change the tradability verdict?

## 1. The idea, stated plainly

FX_H49's own construction bets AGAINST the streak's own direction (a mean-reversion/fade trade). Every cost figure reported so far (§0.7.2's own established convention throughout FX_H45-53) assumed a MARKET order — crossing the spread on both entry and exit, paying the full round-turn spread. A fade trade does not need to chase price with a market order: since the bet is that price comes back toward the entry level, a trader can instead post a resting LIMIT order at a favorable price (the near side of the spread, or better) and simply not trade if price never comes back far enough to fill it. This is a genuinely different, disclosed execution assumption, not a rescue of the underlying statistical finding (which stands unchanged either way).

## 2. What will and will not be modeled, disclosed honestly in advance

**Will be modeled**: three explicit, labeled cost scenarios, computed on the identical frozen FX_H49 event population and frozen fade-direction gross return (no re-specification of the base signal): (a) FULL cost (the already-reported market-order baseline, both legs cross the spread — the existing FX_H49 result, repeated here for direct comparison); (b) HALF cost (one leg passive, one leg aggressive — a standard, disclosed engineering-judgment approximation for a partially-passive execution, not a fill-probability simulation); (c) ZERO cost (both legs fully passive/filled at the favorable side — an idealized best case, explicitly labeled as an upper bound, not a claim that real fills would achieve this).

**Will NOT be modeled, disclosed as a genuine limitation, not glossed over**: actual fill probability (whether a resting limit order would genuinely be reached and filled before the forward-return window elapses), adverse selection (a limit order fills disproportionately on the WORSE-than-expected outcomes — filling exactly when price keeps moving against the fade, and NOT filling when it would have been profitable — a real, known bias in naive passive-execution cost modeling), and queue/latency effects. This screen answers "if a more passive cost assumption is used, does the arithmetic clear the bar" — not "is passive execution genuinely achievable in practice," which is a separate, harder question flagged explicitly as unresolved.

## 3. Construction

Reuses FX_H49's own frozen event population and fade-direction gross return exactly (`scripts/phase_b_intraday_streak_persistence.py`'s own `build_streak_events`/`forward_signed_return` unchanged). Only the cost term changes across the three scenarios. Same pairs (EUR/USD, GBP/USD), same horizons (15m primary, 60m secondary), same dev 2015-2020/validation 2021-2025 split.

## 4. Pass criteria

If the HALF-cost or ZERO-cost scenario clears the two-gate standard (same-signed, significant, both blocks) where the FULL-cost scenario did not, this is reported as a genuine, disclosed execution-dependent finding — explicitly NOT yet a validated tradable strategy, since the fill-probability/adverse-selection gap above remains open. If even the ZERO-cost idealized scenario fails to clear the bar, that is a decisive, final answer: no execution refinement can rescue this specific finding, and passive execution is not the missing piece.

## 5. What will NOT be done

No fill-probability model introduced ad hoc to make a marginal result look better — that is explicitly future work, not bundled into this same pass. No re-optimization of the streak-length threshold or horizon.
