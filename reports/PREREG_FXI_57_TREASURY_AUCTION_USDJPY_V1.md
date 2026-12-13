# PRE-REGISTRATION FXI-57: USD/JPY continues after Treasury auction surprises (13:02 → 14:00 ET), one-shot V1 test 2021-2023 (2026-11-21)

**Origin:** FXI-56 T1 passed discovery (RESEARCH_RULES.md 6.110), pre-registered, not post hoc:
- Dukascopy ρ(bid-to-cover z, USD/JPY 13:02 → 14:00) **−0.191**, Holm .0013, 6/6 years negative;
- FXCM −0.194, Holm .0011;
- first-3-minute positive control −0.37;
- the trade at \|z\| ≥ 1: +2.8 / +3.0 bp net.

Written before any 2021+ auction × FX value has been computed. V1 is spent for this family after this run.

## Rules (frozen; `scripts/fxi_56_treasury_auction_fx.py` construction with FX_YEARS=2021-2023)

- **Auctions:** 2021-2023, 5/7/10/20/30-year coupon, 13:00 close.
- **z:** vs the tenor's previous 8 auctions (2020 auctions as warm-up only).
- **Prices:** USD/JPY Dukascopy (FXCM second source).

## Test

- **Primary:** Spearman ρ(z, USD/JPY 13:02 → 14:00) < 0, one-sided p < .05.
- **Also required:**
  - negative in at least 2 of 3 years;
  - FXCM with the same sign and p < .10.

**Reported:**
- the first-3-minute control;
- the trade at \|z\| ≥ 1 (enter 13:02 against the z sign for USD/JPY, exit 14:00, net of the spread + $7 commission);
- per year.

**Power:** about 140 auctions. At ρ −0.19, power ≈ 0.85.

## Interpretation

- **Pass:** V2 one-shot (2024-2025), then an engineering study (real spreads around 13:00, execution, size) and forward.
- **Fail:** REJECTED.
