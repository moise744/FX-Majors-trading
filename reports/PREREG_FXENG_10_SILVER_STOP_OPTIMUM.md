# PRE-REGISTRATION FXENG-10: let the data choose the stop for the GLD-premium → silver trade (2026-11-27)

**Owner (2026-11-27):** "don't be limited by the stoploss I said, let the research find the optimal stoploss." The owner keeps a fixed dollar risk, so stops are compared by **net R per trade** (= $ per trade ÷ the fixed risk).

**Record:**
- FXENG-9: a 3N safety stop gives +0.019 / +0.003 R (2006-14 / 2015-25), i.e. about $1-5/yr at $15 risk.
- FXENG-7: 2N stop / 3N trail was worse.
- **Stop widths below 2N have never been tested.**

**Disclosure:** 2015-25 was printed for 2N/3N exits before (FXENG-7/9), so a pass is forward-only (F11 shadow). Written before any result of this grid has been computed.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Economic | GLD authorised-participant creation/redemption flow follows the premium (FXI-69) and pushes the metal over the next days. If that pressure starts soon after entry, a tight stop could cut losers early without killing many winners |
| Counterparty | Holders on the other side of the AP flow |
| Prediction a noise pattern would not make | A smooth R curve across neighbouring stop widths, the same shape in both eras |

## Grid (frozen; 21 cells)

**Signal, entry, costs and financing:** exactly as in FXENG-9 (\|z\| > 1.5; entry at the next FX-day close; half-spread each side + 1 bp; financing long Fed funds + 2.5%, short 2.5%).

**Stop:** k × N20 (the 20-day ATR), k ∈ {0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0}. On daily bars the stop is checked on the day's high/low before any trail update (conservative).

**Exit modes:**
- **F5:** fixed stop, exit at the close on day 5;
- **F10:** fixed stop, day 10;
- **T20:** chandelier trail k × N on closes, exit at the latest on day 20.

**Trades:** non-overlapping per cell.

## Selection and check

**Select on 2006-14:** the highest mean net R among cells whose two k-neighbours (same mode) are both positive.

**Check once on 2015-25:**
- the selected cell's mean R > 0, one-sided t-test, p < .10;
- its mean R > the FXENG-9 base (k 3, F5) in 2015-25.

**Reported:**
- the full grid in both eras;
- win rate, best/worst, the longest losing run;
- $/yr at $15 risk;
- the size in oz.

## No rescue

Grid and test frozen; a fail keeps the forward record F11 as registered.
