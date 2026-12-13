# PRE-REGISTRATION FXI-83: independent-era check of the pre-holiday Tokyo-morning USD bid (FXI-63) on USDJPY 2006-2014 (2026-11-22)

**Record:** FXI-63 (2015-2020): PRE (non-gotobi business day before a Japanese holiday break) +2.54 vs ORD −0.88 bp, p .11, 5/6 years (not shown). 2006-2014 has never been used for it (USDJPY validated 6.142). Written before any value is computed.

## Rules (frozen; `scripts/fxi_63_japan_pre_holiday.py` with FX_YEARS=2006-2014; Dukascopy only, since FXCM has no 2006-14 data)

- **Primary:** mean r(PRE) > mean r(ORD), one-sided Welch p < .05.
- **Also required:** PRE > ORD in at least 6 of 9 years.

The script's built-in pass line uses the discovery rule (4 years plus the decay gate), so the decision here is made by the rule above.

**Reported:** the long trade at the real ask/bid + commission.

## No rescue

Frozen.
