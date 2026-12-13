# PRE-REGISTRATION FXI-60: USD/JPY falls in the Tokyo morning on Japanese weekday holidays, one-shot V1 test 2021-2023 (2026-11-21)

**Origin (post hoc, disclosed):** FXI-59 (RESEARCH_RULES.md 6.113), a mechanism test for gotobi.
- Japanese weekday holidays 07:00 → 09:55 JST: **−4.81 bp** (n 83) vs ordinary days −0.82 (two-sided p .012); below ordinary days in 5/6 years.
- FXCM −4.84 vs −0.93.

A plausible reading: with Tokyo banks closed there is no fix-related importer USD demand, while offshore yen buying continues. Written before any 2021+ holiday morning has been computed. V1 is spent for this family after this run.

## Rule (frozen; the FXI-59 construction, 2021-2023)

- **Japanese weekday holidays:** `holidays` Japan.
- **Measure:** r = log(mid 09:55 / mid 07:00) JST, Dukascopy (FXCM second source).
- **ORD:** non-gotobi Tokyo business days.

## Test

- **Primary:** mean r(HOL) < mean r(ORD), one-sided Welch p < .05.
- **Also required:**
  - mean r(HOL) < 0;
  - HOL < ORD in at least 2 of 3 years;
  - FXCM with the same sign.

**Reported:**
- the trade: short USD/JPY 07:00 → 09:55 JST on holidays, net of the spread + $7 commission (about 1.4 bp);
- per year.

**Power:** about 45 holidays. At the discovery difference (−4 bp, sd about 13), t ≈ 2.0, power about 0.6.

## Interpretation

- **Pass:** V2 one-shot, then a forward test. Note the small size: about 15 trades a year at about +3 bp net is about +0.5%/yr on the position.
- **Fail:** REJECTED.
