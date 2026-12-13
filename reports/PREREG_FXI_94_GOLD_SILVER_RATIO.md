# PRE-REGISTRATION FXI-94: gold/silver ratio mean reversion, daily, always with a stop (Dukascopy; discovery 2006-2014, one-shot check 2015-2025) (2026-11-29)

**Source:** a classic relative-value trade in metals-trading books and pairs-trading literature (Gatev, Goetzmann and Rouwenhorst 2006, for the method). Gold and silver share most of their macro drivers; silver's speculative/industrial flows overshoot.

**Novelty:** never tested here. The GLD-premium → silver signal (FXI-67) is different information.

**Data:** Dukascopy gold and silver 1-minute → FX-day mid closes (the FXI-86/88 preparation); both validated from 2006.

Written before any ratio statistic has been computed.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Economic | Speculative and industrial silver flows push silver away from gold for days to weeks; arbitrageurs and metal-switch investors pull it back |
| Counterparty | Momentum-chasing silver traders at extremes |
| What makes them right | Real regime changes (e.g. 2011 silver blow-off, 2020 COVID) when the ratio trends: the stop exists for this |
| Prediction a noise pattern would not make | The reversion trade beats random-direction trades at the same entry days, in both periods |

## Rules (frozen)

**Spread:** S = ln(gold) − ln(silver), at daily mid closes.
- z = (S − 60-day mean) / 60-day sd, prior 60 days only.

**Entry, when flat:**
- z > +2 → long silver / short gold (equal dollar legs), betting the ratio falls;
- z < −2 → the mirror.

**Exits (the first to happen):**
- z crosses 0;
- **stop:** S moves a further k × N20(S) against the trade (N20 = the 20-day mean absolute daily change of S), on closes;
- 20 days.

**Stops:** k ∈ {2, 3, 4}, **primary k = 3**.

**Costs per round trip:** the real half-spreads of both legs at entry and exit + $7/lot commission on both legs (gold $0.07/oz, silver about 1 bp) + financing 2.5%/yr on each leg.

**Unit:** R = the net spread return ÷ the stop distance.

## Tests (discovery 2006-2014)

**Pass if all hold:**
- mean R > 0, one-sided p < .05;
- above the 95th percentile of random-direction trades on the same entry days (500 seeds, same exits);
- positive in at least 6 of 9 years;
- k 2 / 4 the same sign.

**Check 2015-2025 (only if passed; one shot):** mean R > 0, p < .10.

**Reported:** n, win rate, average win/loss, the worst trade, the longest losing run, $/yr at $15 risk.

## No rescue

z 2 / 0, 60 / 20 days and k are frozen.

## WITHDRAWN before any data was touched (2026-11-29)

A novelty re-check found FXI-33 (6.86/6.87): gold/silver ratio 120-day z → 20-day reversion, 2015-2020, NULL. FXI-94 differs only in parameters (60-day z, stop, era), so running it would be a parameter re-try of a closed family (no rescue, §28). Not run; nothing computed.
