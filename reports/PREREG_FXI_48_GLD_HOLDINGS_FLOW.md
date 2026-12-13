# PRE-REGISTRATION FXI-48: do gold ETF (GLD) holdings changes predict the next day's gold move? (2015-2020 discovery) (2026-11-21)

Written before the GLD archive is downloaded. A new information layer (ETF flows; not tested before: the ledger search for "GLD" / "ETF holding" is empty). V1/V2: the file contains later years, but the script reads only 2015-2020 (asserted). The decay gate applies.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Economic | Creations in GLD mean investors bought shares; authorized participants deliver physical gold, often buying it after the fact (the next London session or fix). Flows are also persistent (investor herding) |
| Counterparty | Authorized participants and bullion banks hedging and sourcing metal after the creation |
| Prediction a noise pattern would not make | Today's holdings change predicts the **next** day's gold return in the same direction, **beyond** gold's own prior-day return |

## Data and definitions (frozen)

- **Source:** the SPDR Gold Shares historical archive (XLSX) from `https://api.spdrgoldshares.com/api/v1/historical-archive?product=gld&exchange=NYSE&lang=en`, generic client name, stored in the raw store (SRC-73).
- **Field:** the daily "Tonnes of Gold" in the trust.
- **Validation before use:**
  - dates unique and sorted;
  - no gaps longer than 4 business days;
  - jumps over 5% listed;
  - the 2015-2020 level range plausible (about 600-1,300 t).
- **Change:** Δ_d = tonnes_d − tonnes_(d−1). z_d = Δ_d / the sd of Δ over the prior 60 rows.
- **First-known:** the row for NY date d is used **only from 09:30 New York on the next business day** (conservative: holdings are published after the close).
- **Outcome:** the gold mid log return from 09:30 NY on day d+1 to 09:30 NY on day d+2 (R1), and to 09:30 NY on d+6 (R5). Dukascopy 1-minute mid, the last valid within 15 minutes.

## Tests (Holm across 2)

- **T1:** the regression R1 ~ z_d + the prior gold return (09:30 d → 09:30 d+1). The z coefficient > 0, HAC (5 lags), one-sided.
- **T2:** the same for R5, HAC (10 lags).

**Pass:**
- Holm p < .05;
- the coefficient positive in at least 4 of 6 years;
- the decay gate (2019 + 2020 > 0).

**Reported:**
- a positive control: the same-day correlation of Δ_d with gold's return on day d (expected positive);
- dose (\|z\| > 1.5);
- the trade: follow the sign when \|z\| > 1.5, hold 24 h, costs = the spread + $0.07/oz;
- per year.

**Power:** about 1,450 days.

## No rescue

The windows, z and timing are frozen.
