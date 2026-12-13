# PRE-REGISTRATION F2: forward test of home-hours weakness for EUR and NZD, from 2026-12-01 (2026-11-21)

Origin: FXI-21 (RESEARCH_RULES.md 6.69). The family was not supported (0/8), but EUR (−1.61 bp/day in European hours, negative in 6/6 years) and NZD (−1.71 bp, 5/6) were the two consistent currencies. They were **picked after seeing 8**, so the pick is not evidence. A V1 test would have power of only about 0.4, so V1 is kept. A daily effect accrues about 250 observations a year, so the forward record is the efficient test.

- **Rule (frozen):** the FXI-21 definitions. EUR index 09:00 → 17:00 Europe/Berlin; NZD index 10:00 → 16:00 Pacific/Auckland; weekdays; Dukascopy with FXCM as the second source.
- **Checkpoints:** 12 months (one-sided α .01, both currencies, Holm) and 24 months (α .04). The futility stop at 12 months applies if the mean is ≥ 0.
- **Pass:** mean < 0 at the checkpoint α, both sources the same sign, and the tradable version (sell the currency at the home open, buy back at the close, real spread) > 0 net.
- **Nothing is traded before a pass.**

**Amendment 2026-11-21, before any forward data (cost realism, RESEARCH_RULES.md 6.77):** the tradable check deducts a retail commission of $7 per standard lot round trip in addition to the real spread.
