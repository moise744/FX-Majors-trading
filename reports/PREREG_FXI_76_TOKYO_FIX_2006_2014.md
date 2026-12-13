# PRE-REGISTRATION FXI-76: independent-era check of the Tokyo-fix calendar (gotobi up, Japanese holidays down) on USD/JPY 2006-2014 (2026-11-22)

Written **before the 2006-2014 USD/JPY minute data exists on this machine** (the download starts after this file is saved).

**Record:**
- FXI-20 gotobi (2015-2020 discovery; V1 same sign, half size);
- FXI-59/60/61 Japan-holiday mornings (2015-20 post hoc; V1 p .0001; V2 same sign);
- forward F1 / F10.

## Data validation first (must pass, else the study stops)

The Dukascopy USDJPY 2006-2014 bid + ask minute files are checked year by year:
- rows sorted, no duplicates;
- the frozen share;
- the spread median and p99;
- minute jumps > 1.5%;
- monthly mean vs FRED DEXJPUS (noon) median \|dev\| < 0.2%, max < 1%.

## Tests (the FXI-20 / FXI-59 constructions; Tokyo business days; 07:00 → 09:55 JST; the first valid minute within 20 minutes)

- **T1:** mean r(GOTO) > mean r(ORD), one-sided Welch.
- **T2:** mean r(HOL) < mean r(ORD), one-sided Welch.
- Groups as in FXI-59: HOL = Japanese weekday holidays, GOTO = gotobi days, ORD = other days.
- Holm across the 2.

**Pass (each):**
- Holm p < .05;
- the right sign in at least 6 of 9 years.

**Reported:**
- the trade at the real bid/ask + $7 commission (gotobi long, holiday short) per year;
- the combined calendar (as FXENG-4).

## Interpretation

- **A pass on either:** a second independent era supports the fix-flow effect → F1/F10 prior raised (economics remain spread-sized).
- **A fail:** the 2015-2025 pattern is era-specific.

## No rescue

Windows and calendars are frozen.
