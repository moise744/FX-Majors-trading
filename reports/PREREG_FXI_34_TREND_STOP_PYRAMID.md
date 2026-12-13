# PRE-REGISTRATION FXI-34: the owner's "enter, stop, let it run, add to winners" daily system vs a coin flip (2015-2020 discovery) (2026-11-21)

**Owner idea (2026-11-21):** "I wake up, look at everything, enter here, put the stop here and see what happens. I'm OK to lose, but if it moves in my favour I keep accumulating."

This is written before any result of this system has been computed. The engine is new, so a hand-built boundary case is required before any real run. V1/V2 untouched; the decay gate applies.

**Prior evidence, disclosed:**
- FXI-16: a monthly 3-month trend rule lost money after costs in 2015-2020 (−4.7%/yr).
- FXF-16 and FXE-4: intraday and short-horizon momentum failed.
- MNQ CXS (v24.17): a "small loss, big win" exit does not create an edge.

The prior is therefore low. The question is whether daily stops, trailing and pyramiding, compared with a coin flip, show anything.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Economic | Currency trends persist when slow real-money flows and policy divergence keep pushing one way (fat-tailed runs: Brexit, USD/JPY 2022, the CHF 2015 floor removal) |
| Counterparty | Range traders and option sellers who fade moves that turn into trends |
| What makes them wrong | A regime change they treat as noise |
| Execution | Daily decision at the 17:00 New York close; stops are resting orders |
| Prediction a noise pattern would not make | **The trend-chosen direction beats a coin-flip direction under the identical stop / trail / add rules** |

## Rules (frozen)

**Instruments and data:**
- EURUSD, USDJPY, GBPUSD, AUDUSD, USDCAD, USDCHF, NZDUSD and XAUUSD.
- Dukascopy 1-minute bars, `detector.prepare` validity, 2015-2020 only (asserted).
- Daily open/high/low/close of the mid per FX day, from valid minutes; the spread at the close.

**N and direction:**
- N = 20-day average true range (daily mid), known at the decision close.
- Direction s = the sign of the 20-day close-to-close return.

**Entry:** when flat, at the close, enter 1 unit in direction s at the mid ± half spread.

**Stop:**
- Initial stop: 2N from the first entry, with N fixed for the trade.
- Each later day, checked against that day's mid high/low. Exit at the stop, or at the day's open if the open is already beyond it (a gap).
- After an exit, the same day's close is evaluated for a new entry.

**Trail:** at each close, the stop moves to max(stop, highest close since entry − 3N) for a long (mirror for a short). It never loosens.

**Add (pyramid):**
- At a close ≥ the last entry + 1N (in the trade direction), with fewer than 4 units: add 1 unit at that close.
- Then stop = max(stop, close − 2N).
- All units exit together.

**Costs per unit:**
- half spread at entry and exit;
- commission $7/lot round trip (FX in bp as in FXI-31; gold $0.07/oz);
- financing each day held: the policy-rate differential (base − quote, `policy_rates_v6.csv`; gold = −USD rate for a long) **minus a 1%/yr retail markup** (FXENG-2);
- an open trade at the end of 2020 is closed at the last close.

**Unit of account:** R = 2N / entry price (the first unit's risk). Trade result = the sum of all units' net P&L / R.

**Systems:**
- **A (main):** trend direction + adds.
- B: trend, no adds.
- C: coin-flip direction + adds, 1,000 seeds; each entry gets a random direction.
- D: opposite direction + adds (the opposite-filter control).

## Tests (A; Holm across 2)

- **T1:** the pooled mean net R per trade > 0, one-sided t-test on trades.
- **T2:** A's pooled mean net R > the coin-flip C distribution; p = the share of seeds ≥ A.

**Pass:**
- both Holm p < .05;
- A's net R summed by exit year positive in at least 4 of 6 years;
- the decay gate (2019 + 2020 sum ≥ 0).

**Reported:**
- per instrument;
- B vs A (what adding contributes);
- D;
- win rate, longest losing streak, best trade, the share of profit from the top 10% of trades, and trades per year.

**Power:** about 8 instruments × 15-25 trades/yr × 6 years ≈ 700-1,200 trades. With a trade sd of about 2R, a +0.2R edge has power of about 0.9.

## No rescue

20 days, 2N, 3N, 1N and 4 units are frozen (the classic "Turtle" family, chosen before looking).
