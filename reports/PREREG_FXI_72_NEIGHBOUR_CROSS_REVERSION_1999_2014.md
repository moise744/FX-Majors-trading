# PRE-REGISTRATION FXI-72: independent-era check of neighbour-cross mean reversion (EUR/GBP, AUD/NZD; the F5 family) on 1999-2014 (2026-11-22)

**Record:**
- FXI-27 discovery 2015-2020 PASS (t −3.3 / −2.1, 6/6 years);
- V1 2021-2023 FAIL (slopes about 60% smaller);
- forward F5 (EURGBP).

1999-2014 has never been used for this family. An independent era, fixed before any 1999-2014 cross value is computed. F5 unchanged.

## Rules (frozen; the FXI-27 construction)

- **Crosses from FRED H.10 noon rates:**
  - EURGBP = DEXUSEU / DEXUSUK;
  - AUDNZD = DEXUSAL / DEXUSNZ.
- x = the log cross.
- z = (x − its 120-day mean) / its 120-day sd.
- F20 = x(t+20) − x(t).
- **T:** the slope of F20 on z < 0, HAC (20 lags), one-sided.

**Pass (per cross):**
- p < .05;
- the slope negative in at least 10 of 16 years.

Holm across the 2 crosses.

**Reported:**
- the trade: fade at \|z\| ≥ 1.5, exit at z = 0 or 40 days, cost 3 bp per round trip on the cross + financing 1%/yr;
- per year.

## Interpretation

- **Pass:** reversion holds in a second, earlier era, so 2021-2023 looks like the exception; F5's prior is raised.
- **Fail:** it was a 2015-2020 range-era effect.

## No rescue

Windows are frozen.
