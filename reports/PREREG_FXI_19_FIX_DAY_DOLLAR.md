# PRE-REGISTRATION FXI-19: the month-end fix — dollar weakness into the fix, and the after-fix reversal; one-shot V1 (2021-2023) (2026-11-21)

**Origin, disclosed:** both hypotheses were observed **post hoc** in FXI-18's discovery data (2015-2020, RESEARCH_RULES.md 6.64). They were consistent in 6/6 years on two price sources and specific to fix days (mid-month placebo ≈ 0). By §18 a post-hoc pattern cannot count as discovery evidence, so it is tested here once on **V1 (2021-2023), which no study of this family has touched**. Written before any 2021+ price has been joined to a fix day.

## Counterparty block (§17)

- **H1:** month-end hedge rebalancing by foreign holders of US assets is, on average, USD-selling at the fix (in the 2015-2020 equity uptrend most months required selling USD). Dealers who pre-hedge into the fix push the dollar down into 16:00.
- **H2:** after the fix the pre-positioning unwinds, so the post-fix move partly reverses the hedge-flow direction implied by the month's equity performance.
- **Counterparty:** passive benchmark hedgers trading at the fix regardless of price.
- **Prediction a noise pattern would not make:** both appear on fix days and not at mid-month.

## Rules (frozen; identical construction to FXI-18)

- **Fix days:** the last valid weekday of each month, 2021-01 to 2023-12 (36).
- **USD index:** the mean of the 7 USD-signed majors (Dukascopy); FXCM as the second source. Prices 2021-2023 only (asserted).
- S = NASDAQ100 month-to-date return up to the previous close (FRED, validated).
- **H1:** the mean USD-index log change 15:00 → 16:00 London on fix days < 0 (one-sided t).
  - Trade: buy EURUSD at the 15:00 ask, sell at the 16:00 bid; net pips reported.
- **H2:** Spearman(S, USD 16:00 → 17:00) > 0 (one-sided).
- Holm across H1-H2.
- **Pass:** Holm p < .05 and the predicted sign in at least 2 of 3 years. Placebo (mid-month, the same construction) reported.
- **Power (stated now):**
  - H1: with the discovery effect (−4.5 bp, sd 16) and n 36, about 0.53;
  - H2: with ρ 0.4, about 0.8.

## Interpretation (stated now)

- **H1 passes:** a tradable, flow-based month-end effect (about +4-5 pips per month on EURUSD before considering size). Next: FXCM, then V2 and an engineering study before any money.
- **H2 passes:** the after-fix reversal is real, with direction given by the month's equity performance.
- **Fails:** 2015-2020 was a regime (strong equity uptrend, a particular fix microstructure) that did not persist.

## No rescue

V1 is spent for the fix family after this run.
