# PRE-REGISTRATION FXI-86: gold trend following with a data-chosen stop (discovery 2004-2014, one-shot check 2015-2025) (2026-11-27)

**Owner:** catch big moves, always a stop, a fixed ~$15 risk, and "let the research find the optimal stoploss" (2026-11-27).

**Record:**
- FXI-34/35 tested daily trend rules on 8 instruments in 2015-2020 only (failed; a range era).
- FXI-55 found FX trend worked in 2000-08.
- **Gold has never had its own trend test, nor its 2003-2014 era** (validated, 6.14x).

Written before any gold trend statistic on 2003-2025 has been computed.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Economic | Gold moves on slow macro regimes (real rates, USD, crisis hedging, central-bank buying); slow re-allocation makes moves persist (time-series momentum: Moskowitz, Ooi and Pedersen 2012, including metals) |
| Counterparty | Value/mean-reversion sellers, producer hedgers who sell rallies, and late re-allocators |
| Prediction a noise pattern would not make | Trend entries beat **both** random-sign entries on the same days **and** always-long entries on the same days (gold's 2003-2011 bull drift must not be mistaken for trend skill), in both eras |

## Rules (frozen)

**Data:**
- Dukascopy gold 1-minute → FX-day daily bars (`engine.daily_bars.daily`);
- N = ATR20;
- costs = half-spread each side + $0.07/oz commission;
- financing **long −(Fed funds + 2.5%)/yr, short −2.5%/yr** (FXENG-9 retail convention; FRED DFF).

**Entries (when flat, at the close):**
- **B20:** close beyond the prior 20-day high/low (FXI-35 E1);
- **B55:** the 55-day version (E2);
- **TS:** the sign of the 252-day return, entered at the first close after any exit.

**Exit:**
- initial stop k × N;
- a chandelier trail k × N on closes;
- no adds;
- k ∈ {1, 1.5, 2, 3, 4, 6} (18 cells);
- the engine is `engine.trend_pyramid.simulate` (`add=False`, `k_stop = k_trail = k`);
- unit R = the k × N stop.

**Controls (per cell, the same entry days):**
- random signs (200 seeds);
- **always long**.

## Discovery 2004-2014

**Select:** the cell with the highest mean net R, only among cells whose two k-neighbours (same entry) are both positive.

**It passes only if all hold:**
- t-test p < .05/3;
- above the random-sign 95th percentile;
- above the always-long mean on the same days;
- positive in at least 7 of 11 years.

## Check (only if discovery passes) 2015-2025, one shot

- mean R > 0, one-sided p < .10;
- above the always-long mean.

**Reported:**
- the full grid;
- win rate, average win/loss, the best trade;
- the longest losing run;
- $/yr at $15 risk;
- the size in oz.

## No rescue

Entries, grid, costs and gates are frozen.
