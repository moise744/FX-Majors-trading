# PRE-REGISTRATION FXI-55: trend following on the 7 majors over a long, fresh era (1999-2014 discovery; held-out 2021-2025) (2026-11-21)

**Owner question (2026-11-21):** "we see trends on the charts, why no edge?" Our trend tests (FXI-16, -34, -35) used only 2015-2020, a range-bound era. This is the fair test on an **era never used by any FX study (1999-2014**, including 2008 and the 2014 USD trend). Written before any trend statistic on 1999-2014 or 2021-2025 has been computed. 2015-2020 is reported descriptively (known negative).

**Data:**
- FRED H.10 noon New York rates (SRC-74): DEXUSEU, DEXJPUS, DEXUSUK, DEXSZUS, DEXCAUS, DEXUSAL, DEXUSNZ.
- Validated vs Dukascopy 2015-2025: monthly mean median \|dev\| 0.03-0.05%.
- Holiday NaNs dropped; the largest moves are real events.
- Each series is converted to the value of the currency in USD.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Economic | Slow-moving macro divergence (rates, growth, risk regimes) and gradual institutional re-allocation make currency moves persist over months (time-series momentum: Moskowitz, Ooi and Pedersen 2012; Menkhoff et al. 2012) |
| Counterparty | Central banks smoothing, hedgers and value buyers who lean against trends early |
| Prediction a noise pattern would not make | The trend sign beats random signs on the same months, across most years of an untouched era |

## Strategies (frozen)

**S1, classic time-series momentum (main):**
- at each month-end, for each currency, position = the sign of its 12-month return vs USD;
- scaled to 10% annual volatility using the prior 60-day realised vol, capped at 3× leverage per currency;
- equal weight over 7 (portfolio = the average);
- held one month.
- **Costs:**
  - 1.5 bp per unit of turnover (spread + $7 commission);
  - plus a financing proxy of 1%/yr on gross exposure (a retail swap markup, FXENG-2);
  - **spot-only:** the interest differential (carry) is excluded, because no policy-rate history before 2014 is owned (disclosed; the carry correlation with TSMOM is a known confound).

**S2, the owner's daily system on closes:**
- the FXI-34 rules (20-day direction, 2N stop, 3N trail, add at +1N to 4 units) with N = the 20-day average absolute daily change;
- stops checked on daily closes only (FRED has no high/low; disclosed approximation);
- costs as S1 per unit.
- Compared with the coin-flip direction on the same days (1,000 seeds).

## Tests on 1999-2014 (Holm across 2)

- **T1:** S1 mean monthly net return > 0, one-sided Newey-West (12 lags), and > the random-sign distribution (1,000 draws; p = the share ≥ actual). The larger of the two p-values is used.
- **T2:** S2 pooled mean net R per trade > 0 **and** > the coin-flip distribution (the larger p).

**Pass:**
- Holm p < .05;
- positive net in at least 10 of 16 years.
- (The decay gate is not applicable: discovery ends in 2014 and the held-out years start in 2021; known 2015-2020 weakness is disclosed.)

## Held-out (only if a strategy passes)

**2021-2025 (60 months), the same rules, one-shot:** net > 0, one-sided p < .10, and positive in at least 3 of 5 years. Power is low (at Sharpe 0.5, t ≈ 1.1); a fail there sends the strategy to the forward record, not rejection.

## No rescue

12 months, 60 days, 10% vol, 20/2/3/1/4 and the costs are frozen.
