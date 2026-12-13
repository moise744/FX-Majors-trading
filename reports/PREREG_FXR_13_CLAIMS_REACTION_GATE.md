# PRE-REGISTRATION FXR-13 (gate): does the market react to the weekly US jobless-claims surprise? (USDJPY, EURUSD, gold)

Written 2026-11-29 before any FXR-13 number. Discovery prices 2015-2020 only. Purpose: weekly claims give ~50 releases a year (vs 12 for monthly reports), so an anticipation would have far more cases, but only if the market reacts enough to pay costs.

## Counterparty block (§37)
- Statistical: does the stronger-US move 08:29 → 08:45 NY rise with the claims surprise (fewer claims than forecast = stronger)?
- Economic: claims are the most timely US labour data; a surprise changes rate expectations at the margin.
- Counterparty: traders positioned on the consensus.
- Prediction noise would not give: the same sign in all three instruments and both halves.
- Execution: measured against spread + commission.

## Design (fixed)
- Events: CAL Initial Jobless Claims 2015-2020 (validated calendar), 08:30 NY. **Kept only if no other US release in the calendar is stamped at the same minute** (isolates claims).
- Surprise z = (consensus − actual) / sd of the prior 24 claims surprises (oriented: + = fewer claims = stronger US).
- Move m = stronger-US direction (USDJPY +, EURUSD −, XAUUSD −), close 08:29 → 08:45 NY, bp. Cost = spread at 08:29 + 0.70 bp (FX) or + $0.07 (gold).
- **Pass:** Spearman(z, m) one-sided p < .05 in all three instruments; same sign in both halves (2015-17, 2018-20); mean move in the surprise direction ≥ 2 × cost in at least one instrument.
- Also reported: |z| ≥ 1 subset, +5 and +60 minutes.
If the gate fails, no anticipation work is done on claims.
