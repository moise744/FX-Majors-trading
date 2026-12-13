# PRE-REGISTRATION FXI-49: does the GLD premium/discount at 4:15 pm predict gold the next day? (2015-2020 discovery) (2026-11-21)

Written before any premium-return statistic has been computed. The FXI-48 data file (SRC-73) contains the column "Premium/Discount of GLD Mid Point vs Indicative Value of GLD at 4:15pm NYT"; it was not examined in FXI-48. New hypothesis (arbitrage flow), the same layer. Analysis reads 2015-2020 only; the decay gate applies.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Economic | A premium means ETF demand ran ahead of the metal. Authorized participants sell the expensive shares and buy bullion to create new ones, which is buying pressure in the next London/NY sessions. A discount is the mirror |
| Counterparty | The ETF buyers who paid above the value |
| Prediction a noise pattern would not make | Premium z today → a positive gold return from 09:30 NY the next day, beyond gold's prior return |

## Definitions (frozen)

- **Signal:** prem_d (as reported, %), z_d = (prem_d − the mean of the prior 60 rows) / the sd of the prior 60 rows.
- **Known from:** 09:30 NY on d+1 (conservative; it is published after the close).
- **Outcome and control:** the same as FXI-48 (R1 next 24 h from 09:30 d+1; control = the 09:30 d → 09:30 d+1 return).

## Test

- **T1:** the z coefficient > 0, HAC (5 lags), one-sided, p < .05.

**Pass:**
- the coefficient positive in at least 4 of 6 years;
- the decay gate (2019 + 2020 > 0).

**Reported:**
- dose (\|z\| > 1.5);
- the trade (follow the sign 24 h; costs = the spread + $0.07/oz);
- the correlation of the premium with the same-day gold return (descriptive).

## No rescue

The definitions and windows are frozen.
