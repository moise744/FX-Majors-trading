# PRE-REGISTRATION F5: forward test of EURGBP 20-day mean reversion, from 2026-12-01 (2026-11-21)

Origin: FXI-27 (discovery PASS, slope −34 bp/z) and V1 (−13.4 bp/z, p .09; negative in every year, so 9/9 years). Not tradable on present evidence; forward only.
- **Rule (frozen):** FXI-27 for EURGBP (synthetic from EURUSD/GBPUSD Dukascopy mids; FXCM second source): the 120-FX-day z, F20 = the next 20-day log change; the HAC slope of F20 on z; the trade fades |z| ≥ 1.5 and exits at z = 0 or after 40 days; cost = 1.2 pips + $7/lot commission (real EURGBP quotes once available).
- **Checkpoints:** 24 months (one-sided α .02) and 36 months (α .03). This is a slow effect, so no 12-month look.
- **Pass:** slope < 0 at the checkpoint α, both sources the same sign, and the trade net > 0 after commission.
- **Nothing is traded before a pass.**
