# PRE-REGISTRATION FXF-1: Japan MoF weekly cross-border securities flows -> USDJPY (Phase 2, discovery)

Written 2026-10-07 BEFORE joining the flows to any price. Framework: RESEARCH_RULES.md v4.2 (§7 economic chain, §12 methodology, §13 discovery 2020-01..2023-12 only, §16 costs).

## Economic chain (hypothesis)
1. **Information:** weekly net purchases of securities by designated major investors: foreigners buying Japanese stocks and bonds, and Japanese residents buying foreign securities.
2. **Meaning:** actual capital flows, not opinions.
3. **Participants:** a foreign purchase of Japanese assets needs yen (buy JPY). A Japanese purchase of foreign bonds sells yen.
4. **Currency demand:** Y = foreign net purchases of Japanese securities (liabilities total net) - Japanese net purchases of foreign securities (assets total net). Y > 0 = net yen demand.
5. **Price response, predicted:** after publication, USDJPY falls when Y is high (yen demand persists or is acted on by others), and rises when Y is low.
6. **Honest prior:** the flows happened during the week, so their price effect may already be in that week's move (contemporaneous). The forward test asks whether publication or persistence adds anything.

## Data and point-in-time rules
- **Flows:** `data/flows/mof_weekly_securities.csv` (current file; PIT-verified: only the latest ~3 weeks are revised, by <1%).
- **First-known time:** Thursday 08:50 JST after the week ends (Saturday); if Thursday is a Japanese holiday, the next Japanese business day 08:50 (python `holidays` Japan calendar). The year-end week is checked separately.
- **Price:** owned Dukascopy USDJPY 1-minute bid + spread; mid = bid + spread/2 for measurement; trades use bid/ask.
- **Period:** discovery weeks ending 2020-01 to 2023-12 only (V1 2024-25 untouched).

## Tests (family of 3; Holm)
- **Signal:** z = Y / standard deviation of Y over the prior 52 published weeks (causal).
- **F1:** Spearman rho(z, USDJPY mid return from publication+1 min to +24 h) < 0.
- **F2:** rho(z, return from publication+1 min to Friday 16:00 New York, the end of the trading week) < 0.
- **F3 trade:** if z > +1 sell USDJPY, if z < -1 buy. Enter publication+1 min at bid/ask; exit Friday 16:00 New York. Cost = measured spread at entry and exit, and a 1.2-pip base round trip (the larger of the two is reported as net). One night of swap = policy-rate differential (BIS, known at entry) minus 1%/yr markup each side. Net pips per trade > 0.
- **Positive control (not a pass criterion):** rho(z, USDJPY change during the flow week itself) should be negative if flows matter at all.
- **Baseline control:** an OLS of the F2 return on z plus the prior week's USDJPY return; z must keep its sign.

## Pass bar
- The sign is the predicted (negative) one in both halves (2020-21, 2022-23).
- Holm-adjusted p < .05 for F1 or F2.
- F3 net > 0 in both halves.
- Otherwise: NULL, or MARGINAL if same-signed but not significant.

## Falsification
- The effect should NOT appear for a random weekday entry unrelated to publication: a placebo entering Monday 08:50 JST with the same z.
- If the placebo is as strong, the "publication" mechanism fails.
