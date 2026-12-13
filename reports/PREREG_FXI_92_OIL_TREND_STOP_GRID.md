# PRE-REGISTRATION FXI-92: crude-oil trend following with a data-chosen stop (FRED WTI daily; discovery 1987-2005, one-shot check 2006-2025) (2026-11-29)

**Owner:** catch big moves; always a stop; any stop size; a 40% win rate is fine if the winners are bigger.

**Why oil:**
- commodities show some of the strongest time-series momentum in the literature (Moskowitz, Ooi and Pedersen 2012; Hurst, Ooi and Pedersen 2017, "A century of evidence on trend-following");
- oil has large, persistent macro moves (wars, OPEC, recessions);
- never tested in this programme.

**Data:** FRED DCOILWTICO, WTI spot, daily close, 1986-2026.
- Validated 2026-11-29: 9,547 days; every move above 20% in one day is a real event (1990-91 Gulf war, 2003 Iraq, 2020 COVID);
- one negative print, −$36.98 on 2020-04-20, in the check period;
- **P&L is therefore measured in $ per barrel, not log returns.**

Written before any oil trend statistic has been computed.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Economic | Supply/demand shocks take months to clear (inventories, OPEC decisions, the economic cycle); hedgers and slow capital adjust gradually |
| Counterparty | Producer and consumer hedgers paying to lock prices; early mean-reversion sellers |
| Prediction a noise pattern would not make | The trend sign beats random signs **and** always-long on the same days, in both periods |

## Rules (frozen)

**Signal:** at each daily close, when flat, the direction = the sign of the L-day price change, L ∈ {21, 63, 252} days.

**Risk and exit:**
- stop k × N20 (N20 = the 20-day mean absolute daily $ change), k ∈ {2, 3, 4};
- a chandelier trail of k × N20 behind the best close;
- stops checked on closes (FRED has no high/low; disclosed);
- exit at that close.

**Costs:**
- $0.06/bbl round trip (CFD spread + commission proxy);
- financing 2.5%/yr × \|price\| × days on both sides (no contango/roll yield is modelled for spot; disclosed).

**Unit:** R = net $ ÷ the stop distance.

**Cells:** 3 L × 3 k = 9. Long and short are both allowed.

**Controls (per cell, same entry days):** random signs (200 seeds) and always-long.

## Discovery 1987-01 → 2005-12

**Select:** the highest mean R among cells whose k-neighbours (same L) are positive.

**Pass if all hold:**
- one-sided p < .05/3 (Bonferroni over L);
- above the random 95th percentile;
- above always-long;
- positive in at least 11 of 19 years.

**Also:** all 9 cells are reported.

## Check 2006-2025 (only if discovery passes; one shot)

- mean R > 0, one-sided p < .10;
- above always-long.

**Reported:**
- win rate, average win/loss, the best trade;
- the longest losing run;
- trades per year;
- $/yr at $15 risk.

## No rescue

L, k, costs and gates are frozen.
