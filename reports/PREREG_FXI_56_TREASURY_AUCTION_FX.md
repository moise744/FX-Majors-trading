# PRE-REGISTRATION FXI-56: does US Treasury auction strength keep moving USD/JPY and gold after the first minutes? (2015-2020 discovery) (2026-11-21)

Written before any auction × FX statistic has been computed. MNQ v23.22 found the auction information priced in MNQ within the first minute (12:59 → 13:01 ρ +0.149), with nothing after. FX is untested.

**Data:** TreasuryDirect coupon auctions (`../MNQ-Futures-trading/data/treasury_auctions/coupon_auctions_2011_2025.csv`); 5/7/10/20/30-year notes and bonds, excluding TIPS and FRNs; results at the 13:00 ET close. V1/V2 untouched; the decay gate applies.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Economic | Strong demand (a high bid-to-cover) → lower yields → a weaker USD vs JPY and stronger gold. Slower participants (real money, macro accounts) may adjust after the first minutes |
| Counterparty | Traders who react only to the headline in the first minute |
| Prediction a noise pattern would not make | Post-first-minute continuation in the yield-implied direction, larger for stronger surprises |

## Definitions (frozen)

- **Strength s:** the z of bidToCoverRatio vs the same tenor's previous 8 auctions (at least 6 needed), as MNQ v23.22.
- **Prices:** Dukascopy 1-minute mids, validity; the level at a time = the last valid mid within the previous 5 minutes. 2015-2020 only.
- **Windows:**
  - **first** = 12:59 → 13:02 ET (positive control);
  - **after** = 13:02 → 14:00 ET.

## Tests (Holm across 2; both one-sided Spearman)

- **T1:** ρ(s, USD/JPY after) < 0.
- **T2:** ρ(s, gold after) > 0.

**Pass:**
- Holm p < .05;
- the right sign in at least 4 of 6 years;
- the decay gate (2019 + 2020 in the predicted direction).

**Reported:**
- the first-minute positive controls (expected: USD/JPY ρ < 0, gold ρ > 0);
- a trade: at \|s\| ≥ 1, enter at 13:02 in the predicted direction and exit at 14:00, net of the spread + $7 commission (gold $0.07/oz);
- per year.

**Power:** about 350 auctions.

## No rescue

The windows, z and tenors are frozen.
