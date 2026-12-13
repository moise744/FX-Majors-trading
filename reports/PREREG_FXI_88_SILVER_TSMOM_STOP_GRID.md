# PRE-REGISTRATION FXI-88: silver 12-month time-series momentum with a data-chosen stop (discovery 2007-2014, one-shot check 2015-2025) (2026-11-28)

**Why:**
- FXI-86 (gold) found 12-month TSMOM positive at every stop width and above both controls, but the pick missed the bar (p .018 vs .0167).
- This is **not a rescue of gold** (gold's verdict stays FAIL). It is an independent instrument test of the same published mechanism (Moskowitz, Ooi and Pedersen 2012, metals included).
- Silver Dukascopy 2006-2025 was validated (6.14x); silver has never had a TSMOM test.

Written before any silver trend statistic has been computed.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Economic | Slow macro and industrial-demand regimes; gradual re-allocation; producers hedging into rallies |
| Counterparty | Mean-reversion sellers and producer hedgers |
| Prediction a noise pattern would not make | The 12-month sign beats random signs AND always-long on the same days, in both eras |

## Rules (frozen; FXI-86 TS construction)

- **Data:** silver daily bars from Dukascopy 1-minute (FXENG-9 preparation: FX-day mid OHLC, ATR20 = N, half-spread at the close).
- **Costs:** half-spread each side + 1 bp commission; financing long −(DFF + 2.5%)/yr, short −2.5%/yr.
- **Entry:** when flat, at the close, the sign of the 252-day return.
- **Exit:** stop and chandelier trail k × N, no adds, k ∈ {1, 1.5, 2, 3, 4, 6}.
- **Engine:** `engine.trend_pyramid.simulate`.
- **Controls:** random signs (200 seeds) and always-long, on the same entry days.

## Discovery 2007-2014

- **Select:** the highest mean net R among cells whose two k-neighbours are both positive.
- **Pass if all hold:**
  - one-sided p < .05;
  - above the random-sign 95th percentile;
  - above always-long;
  - positive in at least 5 of the years with trades.

## Check (only if discovery passes) 2015-2025, one shot

Mean R > 0 (p < .10) and above always-long.

**Reported:** win rate, best trade, the longest losing run, $/yr at $15 risk, size in oz.

## No rescue

Grid and gates are frozen.
