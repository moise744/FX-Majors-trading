# Risk-Sentiment and Commodity-Currency Framework

Per `RESEARCH_RULES.md` §0.6.14/§0.6.15. **Every relationship below is a candidate to test, not an assumed rule** — this program's own already-learned lesson at FX_H30 (prior-day VIX level failed to show a stable cross-pair discrimination ordering for an already-established base candidate) is the concrete, on-record reason this discipline is stated so explicitly rather than left implicit.

## 1. Candidate risk-sentiment indicators

| Indicator | Already held locally? | Candidate use |
|---|---|---|
| VIX (CBOE Volatility Index) | Yes — `MNQ-Futures-trading/data/external_macro/fred_vixcls.csv`, read-only reusable | Equity-implied-volatility risk-off proxy — already tested as a conditioning variable at FX_H30 (NULL discrimination) and as a standalone term-structure predictor at FX_H35 (NULL, via VXV/VIX). Under this program, re-test as an EVIDENCE input (a risk-sentiment lean in the macro-state history) rather than only as a technical-screen conditioning variable — a genuinely different use than either prior FX_H30/FX_H35 test. |
| VXV / VIX3M (3-month implied vol) | Yes — `fred_vxvcls.csv` | See VIX term-structure note above (FX_H35). |
| GVZ (CBOE Gold Volatility Index) | Yes — `fred_gvzcls.csv` | A genuinely different "stress" proxy from equity-implied vol (gold/currency-debasement-fear-flavored, not equity-risk-flavored) — not yet tested under either the old FX_H-numbered technical-screen approach or this program. |
| US HY credit spread (ICE BofA, BAMLH0A0HYM2) | Yes, partial coverage (~2023-08 onward) — `fred_bamlh0a0hym2.csv` | Credit-market-specific risk-off proxy, distinct transmission channel from equity vol — already tested as a standalone lagged predictor at FX_H37 (ambiguous: a real probability/magnitude divergence that did NOT cleanly resolve as either a genuine signal or a full artifact). A candidate for re-use as an evidence-ledger risk-sentiment input given this unresolved status, approached with real caution given FX_H37's own disclosed ambiguity. |
| Broad equity indices (S&P 500, DAX, Nikkei) | Partial — DAX and Nikkei narrow-coverage (2020-2023) daily series held locally; no broad US equity index series currently held | Standard "risk-on = equities up" proxy — explicitly NOT to be hardcoded as a rule (§0.6.14); DAX itself already tested as a EUR/USD lead-lag candidate at FX_H34 (NULL, no confound, clean null). |
| Global bond yields / yield curve shape | Only USD-side (DGS10, DGS2, DFII10) held locally | A steepening/flattening/inversion signal is a candidate risk-regime input; no non-USD sovereign yield exists locally (RESEARCH_RULES.md §108's disclosed gap) — this constrains any cross-currency version of this indicator to a USD-side-only proxy for now. |
| Economic Policy Uncertainty (EPU) index | Yes — `epu_monthly.csv` | Already tested at FX_H32 — BLOCKED (a genuine block-bootstrap power limitation at monthly frequency split into within-block terciles, not a weak-evidence NULL). Monthly frequency makes this a poor fit for a daily evidence-ledger input as currently constructed; a coarser, lower-frequency use (e.g. a standing monthly risk-context note, not a daily terciled test) is the more appropriate role for this specific series going forward. |

## 2. Candidate commodity-currency relationships

Per `CURRENCY_MAPS.md`'s own per-currency detail — restated here as the concrete testable pairs:

| Currency | Candidate commodity link | Mechanism (reasonable hypothesis, not yet tested) | Data held locally? |
|---|---|---|---|
| CAD | WTI/Brent crude oil | Canada is a major crude exporter; oil-price moves plausibly drive CAD independent of, or entangled with, broader risk sentiment (§0.6.24's own decomposition question) | No oil-price series currently held locally — a genuine acquisition gap. |
| AUD | Iron ore, coal, broader industrial commodities; China growth proxy | Australia's own terms of trade and China exposure | No industrial-commodity-price series currently held locally. |
| NZD | Dairy (Global Dairy Trade auction) | New Zealand's own outsized dairy-export share | No GDT auction data currently held locally. |
| JPY | Energy imports (oil/gas) | Japan's own large net energy-import dependence — a terms-of-trade channel, distinct from JPY's own carry-funding-currency risk-sentiment channel (these two JPY mechanisms must not be conflated, §0.6.24) | No energy-price series currently held locally. |
| EUR | Energy imports (oil/gas), especially post-2022 | Eurozone's own large net energy-import dependence | No energy-price series currently held locally. |
| CHF | Gold (soft, unconfirmed link sometimes cited) | Historical gold-reserve association — explicitly flagged as a weaker, less-established candidate than the others in this table | Gold-price data not currently held in this project; may exist in the sibling MNQ/XAU-USD program's own corpus (XAU/USD price data) — worth checking before assuming a fresh acquisition is needed. |

**Disclosed gap**: no commodity spot/futures price series (oil, industrial metals, dairy) is currently held anywhere in this project's own data. Testing any of the relationships above requires a fresh, disclosed acquisition (per RESEARCH_RULES.md §0.5.5's own data-search discipline) before any Phase 1 evidence-ledger entry can cite it as a genuine, sourced input — until then, these remain named candidates, not active evidence-ledger inputs.

## 3. Standing discipline

Before any indicator in either table above is used as a live evidence-ledger input (not merely a technical-screen conditioning variable in the old FX_H-numbered sense), it must be logged, tested per §0.6.20/§0.6.21 (does it improve classification accuracy versus a baseline that excludes it), and given an honest `evidence_quality` label per `EVIDENCE_FRAMEWORK.md` §3 — starting at `medium_value` or `unverified`, never `high_value` on first use. An indicator that fails this test should be marked `low_value` and kept in the framework for the record (RESEARCH_RULES.md §71), not silently dropped.
