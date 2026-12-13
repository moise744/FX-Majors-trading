# PRE-REGISTRATION FXI-35: which daily entry, if any, beats a coin flip under the owner's exit? (2015-2020 discovery) (2026-11-21)

Follows lesson R23 (FXI-34): exits shape results but cannot create an edge, so entries are tested against a **coin-flip direction on the same days**, all under identical exits. A structured family (12 classic entries, declared now, before any result), not an open search. V1/V2 untouched; the decay gate applies.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Economic | Breakouts: slow money, stop runs and trend followers push through levels. Pullbacks/reversals: liquidity providers are paid for absorbing over-extension |
| Counterparty | Range sellers and breakout faders (breakouts); late chasers (reversals) |
| Prediction a noise pattern would not make | The entry's direction beats random directions on the **same days** |

## Data, exits and costs (frozen; identical to FXI-34)

- **Data:** 8 instruments (7 majors + gold), Dukascopy daily mid OHLC per FX day, 2015-2020 (asserted). Spread at the close; 6 no-ask days use the previous day's spread.
- **Exit and adds (`engine/trend_pyramid.simulate`):**
  - 2N stop (N = ATR20) and a 3N trail;
  - add a unit per +1N, up to 4;
  - after an exit the same close may re-enter on a new signal.
- **Costs:** spread + $7 commission + financing (rate differential − 1%/yr markup).

## Entries, signal at day i's close (+1 long, −1 short, else none)

| ID | Entry |
|---|---|
| E1 | 20-day breakout: close > the prior 20 days' high → +1; < the prior 20 days' low → −1 |
| E2 | 55-day breakout (the same rule over 55 days) |
| E3 | 50/200-day moving-average cross, on the day of the cross, in the new direction |
| E4 | RSI(2) pullback in the 200-day trend: close > MA200 and RSI2 < 10 → +1; close < MA200 and RSI2 > 90 → −1 |
| E5 | Bollinger (20, 2) reversion: close < the lower band → +1; > the upper band → −1 |
| E6 | NR7 breakout: day i−1 had the narrowest range of 7 days; close i > high i−1 → +1, < low i−1 → −1 |
| E7 | Inside-day breakout: day i−1 inside day i−2; the same rule as E6 |
| E8 | Prior-week breakout: close > the previous calendar week's high → +1; < its low → −1 |
| E9 | 3-day streak reversal: three up closes → −1; three down closes → +1 |
| E10 | Big-day continuation: \|close − prior close\| > 2 N → the sign of the move |
| E11 | Big-day reversal: the same days as E10 → the opposite sign |
| E12 | Squeeze breakout: ATR20/ATR100 < 0.7 and an E1 breakout → its direction |

## Tests (per entry, pooled over the 8 instruments)

- **T1:** mean net R per trade > 0 (one-sided t-test).
- **T2:** mean net R > the coin-flip distribution on the same signal days (1,000 seeds; p = the share of seeds ≥ actual).
- **BH-FDR at q = 0.10** across the 24 tests.

**An entry passes if:**
- both of its tests survive;
- net R summed by exit year is positive in at least 4 of 6 years;
- it passes the decay gate (2019 + 2020 ≥ 0).

**Reported for every entry:** trades, net and gross R, the coin-flip mean and 95th percentile, the no-adds version, win rate, longest losing run, and the by-instrument sign count.

**A pass goes to:** FXCM (second source), then a **one-shot V1 test** (2021-2023) of that single entry.

**Multiplicity:** 12 entries. A pass at this stage is a discovery, not an edge.

## No rescue

All entry parameters are the textbook values above, frozen.
