# PRE-REGISTRATION FXI-53: gold falls the day after a sharp US stock drop (margin-liquidation selling), one-shot V1 test 2021-2023 (2026-11-21)

**Origin (post hoc, disclosed):** FXI-52 (RESEARCH_RULES.md 6.106) predicted safe-haven gains after equity drops and FAILED. Gold went the other way: −31.6 bp the next FX day vs +4.3 on other days (n 60); negative in 4/6 years (2015 −46, 2016 −29, 2017 −20, 2020 −77; 2018 +11, 2019 +14); median −15; −14.9 without 2020.

**Mechanism candidate:** margin-call / de-leveraging sales of liquid winners (gold) after equity losses. Testable; UNRESOLVED.

Written before any 2021+ post-drop gold value is computed. V1 is spent for this family after this run.

## Rules (frozen; FXI-52 construction)

- **Drop day:** NASDAQ100 log return ≤ −2 × its prior-60-day sd (FRED close).
- **Outcome:** gold mid, 17:00 NY d → 17:00 NY d+1 (Dukascopy), 2021-2023. Warm-up equity data from late 2020 as a baseline only.

## Test

- **Primary:** mean gold after drop days < other days, one-sided Welch p < .05.
- **Also required:** the difference negative in at least 2 of 3 years.

**Reported:**
- the trade: short gold for the next FX day after a drop day, costs = the spread + $0.07/oz (about 2 bp);
- per year;
- the count of drop days.

**Power:** about 35-50 drop days (2022 was a bear market). At the discovery difference (−36 bp, sd about 100), t ≈ 2.2, power about 0.65.

## Interpretation

- **Pass:** V2 one-shot, then forward.
- **Fail:** REJECTED.
