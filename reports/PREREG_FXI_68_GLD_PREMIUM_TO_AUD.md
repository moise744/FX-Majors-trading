# PRE-REGISTRATION FXI-68: does the GLD premium predict the Australian dollar over the next 5 days? (discovery 2005-2014) (2026-11-22)

Written before any GLD-premium × AUD statistic has been computed.

**Mechanism candidate (weak, stated honestly):** Australia is a top-2 gold producer, and AUD co-moves with gold. If a GLD premium marks precious-metals demand that the metals then follow (FXI-66/67), AUD may follow too.

**Data:** FRED DEXUSAL noon New York rate (SRC-74; validated in 6.109). The premium for day d (4:15 pm) is known before noon on d+1.

## Rules (frozen)

- **Signal:** z as in `engine.gld_premium.zscore`.
- **Outcome:** log AUDUSD noon d+1 → noon d+6.
- **Control:** AUDUSD noon d → noon d+1.

## Test

- **Primary:** the z coefficient > 0, HAC (10 lags), one-sided p < .05.
- **Also required:** positive in at least 6 of 10 years.

**Held-out (only if a pass):** 2015-2025 one-shot, p < .10, positive in at least 6 of 11 years.

**Reported:** the trade at \|z\| > 1.5 (cost 1.5 bp + financing 1%/yr markup).

## No rescue

The construction is frozen.
