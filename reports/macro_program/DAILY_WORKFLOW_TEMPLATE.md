# Daily FX Macro Map — Template

Per `RESEARCH_RULES.md` §0.6.17. Copy this template into a new dated file (e.g. `reports/macro_program/daily/2026-09-15.md`) on any active research day. **Every claim in a completed report must use probabilistic language** — "evidence currently favors X," never "X will happen"; "current evidence favors USD strength," never "USD will rise"; "EUR/USD is a candidate because EUR and USD evidence are diverging," never "sell EUR/USD." This is a hard requirement, layered on top of RESEARCH_RULES.md §106's own five-kind communication standard. Maintain continuity with the prior day's own report (§0.6.19) — do not treat each day as an independent analysis from a blank slate.

---

## DAILY FX MACRO MAP — [DATE]

### 1. Market regime

[What is happening globally right now — one to a few sentences, not a full news summary.]

### 2. Market attention

[Where does market attention currently appear concentrated — e.g. US inflation, an upcoming FOMC/ECB/BOJ decision, a growth shock, an energy shock, a geopolitical development, a major bond-market move. Name the theme and which currencies are most exposed to it.]

### 3. Risk sentiment

[Risk-on / risk-off / mixed / uncertain, WITH the supporting evidence cited (which market moved which way, and why this is being read as risk-on/off) — never assert a regime label without citing what specifically supports it. If evidence is genuinely mixed, say so; do not force a label.]

### 4. Currency ranking

**Strongest → weakest, based on logged evidence** (cite `evidence_ledger.csv` entry_ids):

1. [Currency] — [one-line reason]
2. [Currency] — [one-line reason]
3. ...

### 5. Biggest macro divergences

[e.g. "USD strong, EUR weak" or "GBP strong, JPY weak" — name the pair(s) this creates candidate research interest in. State explicitly: this is a CANDIDATE for further research, not a trade.]

### 6. Per-currency sections

Repeat for each of USD / EUR / GBP / JPY / CHF / CAD / AUD / NZD (only currencies with genuinely new evidence today need a full update — for others, a one-line "no new evidence, state carried forward" is sufficient, per `EVIDENCE_FRAMEWORK.md`'s own `carried_forward_no_new_evidence` convention):

#### [CURRENCY]

- **Current evidence**: [summary, with entry_id citations]
- **Upcoming catalysts**: [next scheduled release(s), from `RELEASE_MAPS.md`]
- **Policy expectations**: [current lean and whether it shifted today]
- **Economic evidence**: [labor/inflation/growth leans]
- **Risk exposure**: [only if a tested risk-sentiment/commodity relationship exists for this currency, per `RISK_SENTIMENT_AND_COMMODITY_FRAMEWORK.md`]

### 7. Major upcoming releases

For each release in the next relevant window:

| Release | Date/time | Previous | Consensus | Leading-indicator evidence so far | Directional lean | Confidence | Contradictions | What would invalidate this view |
|---|---|---|---|---|---|---|---|---|
| | | | | | | | | |

### 8. Strong-vs-weak candidate pairs

[List candidate pairs from section 5, with a one-line note on liquidity/cost/session/event-exposure considerations per §0.6.23 — explicitly labeled as research candidates, not trades.]

### 9. What changed today

[Specific, evidence-cited changes from yesterday's own report — this section is required whenever any currency's own `overall_state_label` changed in `macro_state_history.csv`.]

### 10. What we are waiting for

[Specific upcoming information that could materially change the current picture — the next scheduled release, an expected central-bank speech, a pending data revision, etc.]

---

**Ledger update checklist for this day** (do not skip):
- [ ] Every new information item logged in `evidence_ledger.csv` with a real `entry_id`, correct `pub_date`/`pub_time`/`pub_timezone`, and an `evidence_quality` classification.
- [ ] `macro_state_history.csv` updated for every currency with genuinely new evidence today (with `supporting_entry_ids` populated) — or explicitly carried forward for currencies with no new evidence.
- [ ] No claim in this report uses deterministic ("will") language.
- [ ] No information used today that was not genuinely publicly available as of today's own date (no hindsight).
