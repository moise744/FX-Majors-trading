# PREREG FXF-18: the US equity opening move → risk currencies for the rest of the session, two-era

**Written 2026-10-18, before any FX outcome was joined to the signal.**

## Hypothesis and chain (§7)
- **Information:** the Nasdaq-100's first 5 minutes of US cash trading (09:30 → 09:34 NY). In the sibling MNQ program this move continues through the session in both eras (ODM1, v23.101-v23.102; positive in 2012-19 and 2020-25).
- **Meaning:** a large opening move in equities shows the day's risk appetite being set by US cash-market order flow.
- **Participants and currency implication:** cross-asset and macro funds and risk-parity hedgers adjust risk exposure through the day. Risk-on means buying the pro-cyclical currencies (AUD, NZD, CAD) and selling the havens (JPY, CHF); risk-off is the reverse.
- **Test:** does the FX risk basket follow the equity opening direction from 09:35 to 15:59 NY?
- **Staleness gate:** "risk-on/risk-off" is famous, so the intraday follow-through is presumed priced until it is shown net.

## Signal
- M = Nasdaq-100 return 09:30 open → 09:34 close.
  - 2015-19: Dukascopy USATECH CFD, frozen-quote sessions dropped (≥ 50 distinct RTH closes).
  - 2020-23: MNQ 1-minute bars from the sibling project (`../MNQ-Futures-trading/reports/_intraday_cache/mnq_1m_24h.pkl`).
- **Trade** when |M| > the causal top tercile of the prior 250 sessions (minimum 120), exactly the ODM1 definition. Direction = sign(M) (risk-on if up).

## FX trade (equal-weight basket; each leg costed at its own measured spread + 0.2 pip)
- **Risk-on** (M > 0): **long AUDUSD, long NZDUSD, short USDCAD** (the pro-cyclical currencies strengthen) and **long USDJPY, long USDCHF** (the havens weaken).
- **Risk-off:** the mirror of every leg.
- Entry at the 09:35 NY open (long buys the ask, short sells the bid); exit at the 15:59 NY close. No stop. No trades across rollover.
- **Unit:** the per-day basket mean net return in bp (5 legs averaged).

## Data and periods
- Dukascopy FX 1-minute bid + spread, **2015-2023**.
- 4 sub-periods: 2015-17 / 2018-19 / 2020-21 / 2022-23.
- 2024-25 (V1) and 2026 (V3) are not loaded.

## Primary test
**PASS needs all three:**
1. pooled day-level basket net > 0, one-sided p < .05;
2. net > 0 in all 4 sub-periods;
3. above the 95th percentile of a sign placebo (each day's direction randomised, 1,000 runs).

## Reported, not gated
- each leg separately (gross and net);
- the §16 default-cost stress;
- by year;
- the correlation of M with the same-window FX move (positive control: FX should move with equities contemporaneously during 09:30-09:34);
- **falsification:** the same rule triggered by a placebo window, the 11:30-11:34 equity move. Should be weaker.

**If it passes:** freeze it as FXC-3, run a power check, then a one-shot on V1 2024-25.

**No rescue; no leg selection after results.**
