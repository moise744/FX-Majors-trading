# PRE-REGISTRATION F1: forward test of the gotobi pre-fix USD bid (USDJPY), from 2026-12-01 (2026-11-21)

Written before any of the forward data exists. Rule frozen from FXI-20: on gotobi days (`engine/gotobi.py`), the USDJPY log change from the first valid minute at or after 07:00 JST (within 20 minutes) to 09:55 JST, compared with all other Tokyo business days. Prices: Dukascopy 1-minute (downloaded after each checkpoint), with FXCM as the second source.

- **Checkpoints (sequential, alpha spent in advance):** after 12 months (about 70 gotobi days) at one-sided α = .01; after 24 months (about 140) at α = .045.
- **Pass:** the gotobi-minus-other difference > 0 at a checkpoint's α, **and** the gotobi mean > 0, **and** both sources agree in sign.
- **Stop for futility:** at 12 months, if the difference is ≤ 0.
- **Reported each checkpoint:** the trade (buy at the 07:00 ask → sell at the 09:55 bid) in pips, by month.
- **Nothing is traded before a pass.** After a pass: an engineering study at the owner's real broker costs.

**Amendment 2026-11-21, before any forward data (cost realism, RESEARCH_RULES.md 6.77):** the tradable check deducts a retail commission of $7 per standard lot round trip in addition to the real spread.
