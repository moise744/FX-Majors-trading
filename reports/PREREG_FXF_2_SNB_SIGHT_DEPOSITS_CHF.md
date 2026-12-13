# PRE-REGISTRATION FXF-2: SNB weekly sight deposits (intervention proxy) -> CHF (Phase 2, discovery)

Written 2026-10-07 BEFORE joining deposits to prices. Framework: RESEARCH_RULES.md v4.2.

## Economic chain (hypothesis)
1. **Information:** domestic banks' sight deposits at the SNB (series GI), Friday level, published the following Monday.
2. **Meaning:** when the SNB buys foreign currency to weaken the franc, it pays with newly created francs, so sight deposits rise. A weekly rise is a public trace of intervention against CHF strength (a fall can mean FX sales, or policy operations).
3. **Participants:** the SNB itself (a very large, persistent counterparty), plus traders who infer that the SNB is active.
4. **Currency demand:** intervention supplies francs, i.e. selling CHF.
5. **Predicted price response:** after publication, a large deposit rise (z > 0) is followed by CHF weakness (USDCHF up), because intervention tends to persist and signals the SNB's resistance level.
6. **Known confounds (disclosed):** since 2022 sight deposits also move with monetary-policy operations (rate hikes, SNB bills, repo absorption), not only FX intervention. The test is reported for 2020-21 and 2022-23 separately.

## Data and point-in-time rules
- **Deposits:** `data/flows/snb_sight_deposits.csv` (SNB data portal, series GI, Friday values).
- **First-known time:** the file shows a Monday 10:00 Zurich publication for the latest week; the historical publication times are **not verified**. Use a **conservative** time of **Monday 17:00 Zurich** (Tuesday 17:00 if Monday is a Swiss holiday).
- **Prices:** Dukascopy USDCHF 1-minute (bid + spread; median-spread fill for missing ask days). A synthetic EURCHF (EURUSD x USDCHF) is measurement only.
- **Period:** discovery weeks 2020-01 to 2023-12 only.

## Tests (family of 3; Holm)
- **Signal:** z = (weekly change in GI) / standard deviation of weekly changes over the prior 52 weeks (causal).
- **G1:** Spearman rho(z, USDCHF mid return from entry to +24 h) > 0.
- **G2:** rho(z, USDCHF return from entry to Friday 16:00 New York) > 0.
- **G3 trade:**
  - if z > +1 buy USDCHF; if z < -1 sell;
  - enter at bid/ask, exit Friday 16:00 New York;
  - cost = measured spread with a 1.6-pip base-case floor;
  - swap = USD-CHF policy differential minus a 1%/yr markup per night (Monday-to-Friday holds cross the Wednesday triple roll: 5 nights charged).
  - Pass condition: net pips > 0.
- **Lean-against control (descriptive):** rho(z, the same week's USDCHF move) is expected to be **negative** (the SNB intervenes against CHF strength).
- **Secondary (descriptive):** the same G2 measured on synthetic EURCHF.

## Pass bar
- The predicted (positive) sign in both halves (2020-21, 2022-23).
- Holm p < .05 for G1 or G2.
- G3 net > 0 in both halves.
- Otherwise NULL (or MARGINAL if same-signed but not significant).
