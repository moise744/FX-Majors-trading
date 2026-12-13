# PRE-REGISTRATION FXF-3: US weekly jobless claims (first prints) -> USD (Phase 2, discovery)

Written 2026-10-07 BEFORE joining claims to FX prices. Framework: RESEARCH_RULES.md v4.2. New for FX: earlier programs tested NFP/CPI/FOMC reactions (null as forecasts), never weekly claims, and never the follow-through after the first minutes.

## Economic chain (hypothesis)
1. **Information:** the first print of US initial jobless claims (the earliest weekly labour-market reading), Thursday 08:30 ET.
2. **Meaning:** rising claims mean a softening labour market.
3. **Expectations:** softer labour means lower expected Fed rates.
4. **Participants:** rates traders and FX desks reprice USD rate differentials.
5. **Currency:** lower expected US rates mean less demand for USD.
6. **Predicted price response:** a claims surprise up -> USD down. Positive control: the immediate 08:29->08:35 reaction. **The question is the follow-through after 08:35**: does the move continue for hours or into the next day (slow absorption), or is it fully priced within minutes?

## Data and PIT rules
- **Claims:** `data/prerelease/claims/claims_first_prints.csv` (ALFRED first vintages, PIT-verified in the MNQ project); first-known = vintage_date 08:30 New York.
- **Surprise:** s = ln(first print / mean of the prior 4 first prints); z = s / sd(s over the prior 52 weeks). A point-in-time consensus is not owned (DATA-LIMITED), so this naive expectation is used and disclosed.
- **USD index:** the mean of the 7 USD pairs' signed mid returns (USD as base = +, USD as quote = -), Dukascopy 1-minute, median-spread fill.
- **Period:** discovery releases 2020-01 to 2023-12 only.

## Tests (family of 3; Holm)
- **Positive control K (descriptive):** rho(z, USD index 08:29->08:35) < 0.
- **H1 follow-through, same day:** rho(z, USD index 08:35->12:00 ET) < 0.
- **H2 follow-through, next day:** rho(z, USD index 08:35 -> next day 08:30 ET) < 0.
- **H3 trade (EURUSD, the cheapest pair):**
  - if z > +1 buy EURUSD (USD down); if z < -1 sell;
  - enter 08:35 ET (5 minutes after the release, realistic manual), exit 12:00 ET;
  - costs: measured spread, with a 1.0-pip floor plus 1 pip of release slippage;
  - pass condition: net pips > 0.
- **Descriptive:** rho(K, 08:35->12:00) (does the first reaction continue?), and COVID 2020 shown separately because claims then reached millions.

## Pass bar
- The predicted (negative) sign in both halves (2020-21, 2022-23) for H1 or H2, with Holm p < .05.
- H3 net > 0 in both halves.
- Otherwise NULL, or MARGINAL if same-signed and not significant.
