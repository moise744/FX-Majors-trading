# PRE-REGISTRATION FXI-4: are big intraday swings unwinds of crowded speculative positions? (2026-11-18)

Written **before** positioning data is joined to any movement or control.

**Data:**
- CFTC Traders in Financial Futures, leveraged funds, weekly (owned: `../MNQ-Futures-trading/data/cftc_cot/{eurusd,gbpusd,usdjpy}_tff_weekly.csv`);
- the S2 movement catalogue and matched controls for **EURUSD, GBPUSD and USDJPY** (the three pairs with positioning data), 2015-2020.

**Novelty:** FX_H27/28/38-40 tested positioning as a forward predictor of returns (NULL). FXI-4 asks a different question, about the anatomy of moves: FXL-1 showed big swings are mostly slow, hours-long grinds. Are they more common when speculators are crowded, and do they run **against** the crowd (forced unwinding)?

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Statistical | Do big swings start more often when leveraged-fund positioning is at an extreme than matched quiet windows do? Do those swings run against the crowd? |
| Economic | Crowded positions are fragile: losses or risk limits force many holders to exit at once, and their exits move the price for hours |
| Counterparty | The crowded leveraged funds, forced to buy back or sell at a worse price; the other side are the liquidity providers and the contrarians |
| What makes them wrong | A position that is too large relative to the market's capacity to absorb its exit |
| Execution | Not tested here (description). COT arrives three days late (Friday for Tuesday), so any later rule may only use the published report |
| Prediction a noise pattern would not make | Swings against the crowd outnumber swings with the crowd **when crowding is extreme**, but not when positioning is neutral (falsification set) |

## Definitions (frozen)

- **Crowding:** c = net leveraged-fund position / open interest. Its **percentile over the previous 156 weekly reports** (3 years; causal; at least 104).
  - The report used for a case is the latest with first_known ≤ t0. First-known is Friday 15:30 ET of the report week, per `engine.pit.cot_first_known`, which also handles holiday weeks.
- **Pair orientation:** euro and pound futures long = long EURUSD / GBPUSD; yen futures long = long JPY = short USDJPY, so for USDJPY the crowd's pair position is −c.
- **Extreme:** percentile ≥ 90 (crowd long the pair) or ≤ 10 (crowd short). Neutral: 30-70.

## Tests (Holm across T1-T2)

- **T1:** the share of movements starting in an extreme state is higher than the mean share of their matched controls (paired, one-sided Wilcoxon).
- **T2:** among movements starting in an extreme state, the share whose direction is **against** the crowd is greater than 50% (one-sided binomial).
- **Falsification (reported, not a test):** the same share among movements starting in a neutral state (expected about 50%).

Reported by pair and by year. **Pass:** Holm p < .05 and the same sign in at least 4 of 6 years.

## Limits (stated now)

- only three pairs;
- COT is weekly and late, so the state is up to 10 days stale;
- leveraged funds are only part of the market;
- controls exist mainly in calmer regimes.

## No rescue

The percentile window, thresholds and pair orientation are frozen.
