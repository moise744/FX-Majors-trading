# PRE-REGISTRATION FXI-52: after a sharp US stock-market drop, do the yen, the Swiss franc and gold keep rising the next day? (2015-2020 discovery) (2026-11-21)

Written before any post-drop statistic has been computed. Not tested before (the ledger has a weekday safe-haven lead, FXI-26; equity opening/closing moves → FX were tested intraday, FXF-18/19). New family. V1/V2 untouched; the decay gate applies.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Economic | After a sharp equity sell-off, leveraged and carry positions are cut over several days (margin, risk limits, VaR); funding currencies (JPY, CHF) and gold are bought gradually |
| Counterparty | Funds forced to de-lever on risk limits |
| Prediction a noise pattern would not make | A safe-haven gain on the day **after** big drops, larger than after ordinary days, and growing with the size of the drop |

## Data and definitions (frozen)

- **Equities:** the FRED NASDAQ100 daily close (`../MNQ-Futures-trading/data/long_history/fred_NASDAQ100_1986_2026.csv`; the 16:00 ET close, known before the 17:00 NY FX close). Drop day d: the log return ≤ −2 × its sd over the prior 60 days.
- **Outcome:** the next FX day, 17:00 NY d → 17:00 NY d+1. The returns of:
  - the JPY index and the CHF index (`ccy_index`, Dukascopy daily 17:00 mids);
  - gold (Dukascopy mid).
- 2015-2020 only, asserted.
- **Control:** all other days.

## Tests (one-sided Welch: drop days > other days; Holm across 3)

- **T1:** JPY index.
- **T2:** CHF index.
- **T3:** gold.

**Family claim:**
- at least 2 of 3 with Holm p < .05;
- the drop − other difference positive in at least 4 of 6 years (pooled over the 3);
- the decay gate.

**Reported:**
- dose: the regression of next-day returns on the equity z (all days, HAC);
- a trade: long the safe-haven basket (equal JPY / CHF / gold) for the next FX day, cost about 2 bp;
- counts per year.

**Power:** about 60-90 drop days.

## No rescue

The threshold, windows and assets are frozen.
