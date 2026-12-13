# PRE-REGISTRATION FXI-91: academic FX factors with stops: cross-sectional momentum and "dollar carry" (FRED, discovery 1991-2005, one-shot check 2006-2025) (2026-11-29)

**Owner (2026-11-29):** "research everywhere... books... even a 40% win-rate strategy can be profitable; always a stop."

**From the literature, never tested in this programme:**

| Paper | Idea |
|---|---|
| Menkhoff, Sarno, Schmeling, Schrimpf (2012, JFE), *Currency momentum strategies* | Buy recent winner currencies, sell recent losers |
| Lustig, Roussanov, Verdelhan (2014, JFE), *Countercyclical currency risk premia* | "Dollar carry": go long all foreign currencies when foreign short rates on average exceed US rates; long USD otherwise |

**Earlier, related:**
- FXI-55: time-series trend 1999-2014;
- the G10 carry engine (cross-sectional carry, about 2%/yr).

**Disclosed:**
- 1999-2005 overlaps FXI-55's era (a different, time-series signal);
- 2006-2025 overlaps the minute-level FX studies (different horizon and signal).

Written before any result.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Economic | **Momentum:** slow reaction to macro news, and central banks leaning against moves. **Dollar carry:** investors demand a premium for holding foreign currencies when US rates are low (bad times for the dollar) |
| Counterparty | **Momentum:** central banks smoothing and value traders. **Dollar carry:** hedgers paying for USD insurance |
| Prediction a noise pattern would not make | **Momentum:** beats random winner/loser assignments of the same size. **Dollar carry:** beats both always-long-USD and always-short-USD |

## Data

**Exchange rates:** FRED H.10 noon New York rates as values of CAD, JPY, CHF, AUD, NZD and GBP in USD; EUR from 1999-01 (6 currencies before 1999).

**Interest rates:** OECD 3-month interbank rates (FRED IRSTCI01*M156N), monthly averages.
- Used with a **1-month lag**: the decision at the end of month m uses month m−1.
- The NZ series ends 2024-12 and is held at its last value after that (disclosed).

## Strategies (monthly; decide at the last FRED close of each month; hold the next month)

| ID | Rule |
|---|---|
| **M1** | Cross-sectional momentum, 1-month formation: long the top 2, short the bottom 2 currencies by past 1-month return |
| **M3** | The same with 3-month formation |
| **DC** | Dollar carry: AFD = mean(foreign rates) − US rate. If AFD > 0, long all foreign currencies equally; otherwise short all |

**Stops (always):**
- each leg has a stop at k × N20 from entry (N20 = the 20-day mean absolute daily change), checked on daily closes;
- once stopped, the leg is flat until the next rebalance;
- k ∈ {2, 3, 4}, **primary k = 3** (fixed now); 2 and 4 are reported for robustness.

**Returns per leg:**
- spot change;
- plus interest accrual (r_i − r_US)/12 per month, pro-rata to days held (sign by side);
- minus costs: 3 bp per leg per rebalance + a 1%/yr financing markup.
- Portfolio = the mean of leg returns.

## Tests (discovery 1991-01 → 2005-12; Holm across the 3 primaries)

**Each primary passes if all hold:**
- the mean monthly net return > 0, Newey-West one-sided p, Holm < .05;
- positive in at least 9 of 15 years;
- the same sign at k 2 and 4;
- **M1/M3:** above the 95th percentile of 500 random long-2 / short-2 assignments;
- **DC:** above both always-long-USD and always-short-USD.

**Check 2006-2025 (passes only, one shot):** mean > 0, one-sided p < .10.

**Reported:**
- annual return and volatility;
- Sharpe;
- per-leg win rate;
- average win/loss in R (R = the stop distance);
- per year;
- $/yr at $15 risk per leg.

## No rescue

Formations, k, costs and lag are frozen.
