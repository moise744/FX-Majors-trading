# PRE-REGISTRATION FXI-20-V1: one-shot V1 (2021-2023) test of the gotobi pre-fix effect in USDJPY (2026-11-21)

Written before any 2021+ USDJPY price has been joined to the gotobi calendar. The discovery result (RESEARCH_RULES.md 6.66): gotobi 07:00 → 09:55 JST +2.21 bp vs other days −0.82, positive in 6/6 years, FXCM reproduced, decay gate passed.

- **Rules:** exactly FXI-20 T1, including the start at the first valid minute at or after 07:00 JST within 20 minutes; `scripts/fxi_20_gotobi.py` with FX_YEARS=2021-2023; Dukascopy primary, FXCM second source.
- **Test (one-sided):** gotobi-minus-other mean > 0 **and** gotobi mean > 0.
- **Pass:** p < .05 (both parts; a single test, no Holm) and the gotobi-minus-other difference positive in at least 2 of 3 years.
- **Power:** see the RESEARCH_RULES.md row (computed from the discovery effect before the run).
- **Reported:** the post-fix window, the dose (month-end/25th), and the trade (buy 07:00 ask → sell 09:55 bid) by year.
- **Interpretation:**
  - **pass:** the first flow effect confirmed on held-out years. Next: FXCM V1, then V2 (2024-2025) one shot, then an engineering study (size, costs at a real broker, a stop), and a forward record before money;
  - **fail:** REJECTED (V1).
- **No rescue:** V1 is spent for the gotobi family.
