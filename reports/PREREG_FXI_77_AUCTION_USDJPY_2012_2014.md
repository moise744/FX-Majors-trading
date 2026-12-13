# PRE-REGISTRATION FXI-77: independent-era check of the Treasury-auction USD/JPY follow-through (13:02 → 14:00 ET) on 2012-2014 (2026-11-22)

**Record:**
- FXI-56 discovery 2015-2020 PASS (ρ −0.191, both sources);
- FXI-57 V1 2021-2023 FAIL (ρ +0.05; first-3-minute reaction stronger).

2012-2014 has never been used (USDJPY minute data validated 6.142; auctions from 2011, z needs 8 prior auctions). Fixed before any 2012-2014 auction × FX value is computed. **Not a tradable test** (V1 showed decay); it is informational: was the slow adjustment present before 2015?

## Rules (frozen; `scripts/fxi_56_treasury_auction_fx.py` with FX_YEARS=2012-2014; USDJPY line only)

- **Primary:** Spearman ρ(bid-to-cover z, USDJPY 13:02 → 14:00) < 0, one-sided p < .05.
- **Also required:** negative in at least 2 of 3 years.
- **Reported:** the first-3-minute control.
