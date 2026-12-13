# PRE-REGISTRATION FXI-27-V1: one-shot V1 (2021-2023) of neighbour-cross mean reversion (2026-11-21)

Written before any 2021+ price has been used for this family. Discovery: AUDNZD and EURGBP both PASS (RESEARCH_RULES.md 6.78), FXCM-reproduced; AUDNZD the strongest; the specificity check shows a general mild FX mean reversion in 2015-2020.

- **Rules:** exactly FXI-27 (`scripts/fxi_27_neighbour_crosses.py` with FX_YEARS=2021-2023; the 120-day z warm-up uses 2020 prices, which are discovery data, as baseline only). Dukascopy primary, FXCM second.
- **Test per cross (one-sided):** HAC slope < 0. **Pass:** Holm (2) p < .05 and the slope negative in at least 2 of 3 years.
- **Power (stated now):** about 0.6 for AUDNZD at the discovery slope (t about −2.3 expected over 3 years), lower for EURGBP.
- **Reported:** the trade (net of the assumed costs) by year; the random-entry placebo; the general-FX check (EURUSD, USDJPY, AUDUSD) over the same years, to see whether 2021-2023 was trending for all FX.
- **Interpretation:**
  - **pass for AUDNZD:** the first relative-value effect confirmed on held-out years. Next: V2 one shot, an engineering study (real AUDNZD quotes, stop rules, size) and a forward record before money;
  - **fail:** the 2015-2020 range-bound regime did not persist.
- **No rescue:** V1 is spent for FXI-27.
