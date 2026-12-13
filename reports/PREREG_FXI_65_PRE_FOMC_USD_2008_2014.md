# PRE-REGISTRATION FXI-65: independent-era check of the pre-FOMC USD weakness (the F7 family) on 2008-2014 (2026-11-21)

**Record:**
- FXI-40 discovery 2015-2020: −13.7 bp vs placebo, 6/6 years, both sources;
- FXI-41 V1 2021-2023: −8.5 bp, p .072 (FAIL narrowly);
- forward test F7 locked.

**Why this is allowed:** 2008-2014 has never been used for this family (or any FX test with these FRED noon rates). It is an **independent period**, not a re-look at V1/V2. The rule is fixed before any 2008-2014 FOMC value is computed. F7 stays unchanged whatever happens here.

## Rules (frozen)

- **Events:** FOMC statement dates 2008-2014 (`data/events/fomc_meeting_dates.csv`, about 56). Statements at 14:15 ET (14:00 from 2013).
- **Window:** FRED H.10 noon New York rate on the business day before the statement → noon on the statement day (both noon fixes precede the announcement).
- **Measure:** the USD index = minus the mean log value of the 7 currencies (EUR, JPY, GBP, CHF, CAD, AUD, NZD) vs USD.
- **Placebo:** noon-to-noon windows ending Tue-Fri, excluding ±2 days of any statement date.

## Test

- **Primary:** event − placebo < 0, one-sided Welch p < .05.
- **Also required:** event − placebo negative in at least 4 of 7 years.

**Reported:**
- per year;
- per currency;
- median;
- share negative.

**Power:** about 56 events, daily sd about 35 bp. At the discovery size, t ≈ 2.9; at the V1 size, t ≈ 1.8.

## Interpretation

- **Pass:** a second independent era supports the lean (with 2015-2020), so it is PROMISING, still in the F7 forward test before any money.
- **Fail:** the lean is weaker; F7 continues unchanged.

## No rescue

The window and placebo are frozen.
