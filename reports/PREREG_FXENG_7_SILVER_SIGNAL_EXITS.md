# PRE-REGISTRATION FXENG-7: exits for the SUPPORTED GLD-premium → silver signal (engineering; select on 2006-2014, validate on 2015-2025) (2026-11-22)

Written before any exit comparison has been computed. The signal is frozen (FXI-67): z > 1.5 → long silver, z < −1.5 → short. Entry at the **17:00 NY close of day d+1** (the daily-bar version; the research entry was 09:30 d+1; disclosed). Non-overlapping: no new entry while a trade is open.

## Exits (the grid, frozen)

| ID | Exit |
|---|---|
| H5 | Hold 5 FX days, exit at the close |
| H10 | Hold 10 FX days |
| ST | The owner's stop/trail without adds: 2N initial stop, 3N trail (N = silver ATR20 of daily mid bars; `engine/trend_pyramid.simulate` with add=False) |
| STA | The same with adds (+1N, up to 4 units) |

**Costs:**
- the silver half spread at entry and exit (Dukascopy, the rolling median fill);
- 1 bp commission;
- financing per night: long Fed funds + 2.5%, short 2.5%.

**Selection:** the highest per-trade Sharpe on 2006-2014.

**Validation (one-shot):** on 2015-2025, the selected exit must beat H5 in mean net return per trade (and is reported with per-year values). If the selected exit is H5 itself, H5 stays.

**Reported:** for every exit: trades, mean net %, Sharpe, win rate, worst trade, and the max drawdown on a $10k position.

## No rescue

The grid is frozen.
