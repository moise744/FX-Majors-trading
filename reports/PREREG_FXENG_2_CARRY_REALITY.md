# PRE-REGISTRATION FXENG-2: what would G8 carry have paid a retail account, 2015-2025? (engineering, descriptive) (2026-11-21)

**Why engineering, not discovery.** Carry (long high-rate, short low-rate currencies) is a decades-old published premium (Lustig-Verdelhan; Menkhoff et al.), not something to "discover". Its Sharpe is about 0.3-0.5 a year with crash risk. With 6 years of discovery data, power to show it statistically is about 0.17, and with all 11 years about 0.3. **No significance test can settle it here, so none is claimed.** The study answers the owner's practical question: what it would have paid, after realistic costs, year by year, and how bad the worst months were. **This uses V1 and V2 for the carry family descriptively; no confirmatory claim is ever made for carry from these years.** Written before any carry return has been computed in v6.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Economic | Investors are paid to hold high-yield currencies that crash in global risk-off episodes (a crash-risk premium) |
| Counterparty | Funders and hedgers in low-rate currencies; risk-averse holders who pay to avoid crash exposure |
| What makes them wrong | Nothing: it is a premium for bearing crash risk, not a mispricing. It loses when crashes come |
| Execution | Retail carry is earned through broker swap/rollover rates, which carry a markup over interbank rates. The markup is the binding uncertainty |

## Data (validated)

- **Policy rates:** `data/macro_fundamental/policy_rates_v6.csv`:
  - BIS daily policy rates (spot-checked against 12 known decisions);
  - the EUR leg replaced by the ECB **deposit facility** rate (official ECB data portal; 6 known values checked), because the BIS series carries the refinancing rate, about 0.5 pt too high for euro money markets in 2016-2022;
  - JPY 2015-01 to 2016-09 filled from the BoJ's announced rates (0.1%, then −0.1% from 2016-02-16), because the BIS series starts at 2016-09-21.
- **Spot:** Dukascopy mids of the 7 USD majors (`detector.prepare`); the month-end value is the last valid mid of the last FX day of the month.
- **Second source:** the ECB daily reference rates (`data/macro_fundamental/ecb_fx_daily.csv`, an independent official source) for the spot leg, as a reproduction.

## Rule (frozen; as the archived engine `engine/carry_portfolio.py`, adapted to the 8 owned currencies)

- At each month-end, rank USD, EUR, JPY, GBP, CHF, CAD, AUD and NZD by the policy rate known that day.
- **Long the top 3, short the bottom 3**, equal weights of +0.5/3 and −0.5/3; gross exposure 1; dollar-neutral.
- Hold one month.
- **Return per month** = Σ w_i × (the spot change of currency i vs USD + (r_i − r_USD) / 12 / 100).

## Costs (scenarios; the main reading at 1.0%/yr)

- **Spread** on rebalancing: the real Dukascopy spread × turnover.
- **Swap markup** on gross notional: 0, 0.5, **1.0** and 2.0 % per year (a retail broker typically charges 0.5-2.5%/yr over interbank on each leg). Disclosed: the true markup depends on the broker; the owner should check their broker's swap table.

## Reported

- Annual net return by year and over 2015-2025, the Sharpe ratio, the share of positive months.
- Worst month and worst 12 months; maximum drawdown.
- A **crash list**: months below −2%, with their dates.
- Interest income vs spot part.
- The Dukascopy vs ECB-reference reproduction.
- A $500 account at 1:1, 2:1 and 5:1 leverage: the 11-year path and the worst drawdown in $.

## Interpretation (stated now)

- Positive net after a 1%/yr markup, with a tolerable drawdown: carry is a modest, slow income with crash risk, usable only with low leverage. **Never a "steady daily income".**
- Negative or flat at a 1% markup: retail carry does not pay for this period; the premium is eaten by markups and crashes.

## No rescue

Universe, ranking, k, weights, rebalancing, cost scenarios are frozen.
