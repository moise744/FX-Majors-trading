# PRE-REGISTRATION FXI-74: does interest-rate dispersion tell us when FX trends (follow) vs ranges (fade)? (discovery 1999-2014; held-out 2015-2025) (2026-11-22)

Written before any dispersion × strategy statistic has been computed. Motivation: 6.139 (FX majors alternate trending and ranging eras; trend won 2000-08, reversion won 2015-20).

**Data:** OECD short-term rates on FRED (IRSTCI01{US,EZ,JP,GB,CH,CA,AU,NZ}M156N), monthly; validated vs `policy_rates_v6` 2015-24 (corr 0.93-1.00, mean gap ≤ 0.28 pt). FX = FRED H.10 noon (SRC-74).

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Mechanism | When policy rates diverge, there is sustained capital flow toward higher-rate / stronger-growth currencies (trends). When they converge (near zero everywhere), flows lack a direction, and dealers and value buyers pull prices back (ranges) |
| Prediction a noise pattern would not make | Trend-following earns more when dispersion is high, and fading earns more when dispersion is low, out of sample |

## Definitions (frozen)

- **Dispersion** D_m = the cross-sectional sd of the 8 short rates for month m − 2 (a 2-month publication lag, conservative).
- **Regime:** HIGH if D_m > the median of D over the prior 60 months, else LOW.
- **TS:** the FXI-55 S1 12-month TSMOM (10% vol target, 1.5 bp turnover cost + 1%/yr financing; spot only).
- **MR:** at each month-end, position = −sign(z) for currencies with \|z\| ≥ 1, where z is the 120-day z of the log rate. The same vol scaling and costs, held one month.

## Tests (Holm across 2)

- **T1:** mean TS monthly net in HIGH − in LOW > 0 (one-sided Welch).
- **T2:** the SWITCH book (TS in HIGH months, MR in LOW months): mean monthly net > 0, one-sided Newey-West (12 lags).

**Pass:**
- both Holm p < .05;
- SWITCH positive in at least 9 of 16 years.

**Reported:**
- TS and MR alone;
- MR in HIGH − in LOW;
- per year.

**Held-out (only if a pass):** 2015-2025 one-shot; SWITCH > 0 one-sided p < .10 and > both TS and MR alone.

## No rescue

The lag, window and median rule are frozen.
