# PRE-REGISTRATION FXI-38: retail attention (Wikipedia page views) → next-week gold and currency returns (2015-2020 discovery) (2026-11-21)

Written before any page-view data is downloaded. A new information layer: no attention data has been used in this repository. V1/V2: the views are fetched to 2025 into the raw store, but this script reads only 2015-07-01 → 2020-12-31 (asserted). The decay gate applies.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Economic | Retail investors buy what grabs their attention (Barber-Odean 2008; Da-Engelberg-Gao 2011, "In search of attention"). Attention spikes mark late, uninformed demand; prices then partly reverse |
| Counterparty | Late retail chasers attracted by headlines and price spikes |
| What makes them wrong | Buying after the move, paying an attention premium |
| Prediction a noise pattern would not make | Abnormal attention predicts a **negative** next-week return **beyond the prior-week return** (attention adds information beyond momentum or reversal in price alone) |

## Data (frozen)

**Source:** Wikimedia REST page-view API: English Wikipedia, all access, user agent, daily.
- Generic client name, no personal details.
- Raw responses are stored in the raw store.

**Articles:**

| Asset | Articles |
|---|---|
| Gold | "Gold_as_an_investment" + "Gold" (summed) |
| USD | "United_States_dollar" |
| EUR | "Euro" |
| JPY | "Japanese_yen" |
| GBP | "Pound_sterling" |
| CHF | "Swiss_franc" |
| CAD | "Canadian_dollar" |
| AUD | "Australian_dollar" |
| NZD | "New_Zealand_dollar" |

**First-known:** day d's views (UTC) are used only from the FX close of the next FX day (17:00 NY on d+1 or later).

**Attention z:** A_d = (log views_d − mean of the prior 60 days) / sd of the prior 60 days. The signal at decision close t uses the latest fully known day.

**Outcomes:**
- Gold: the log return of the daily 17:00 NY mid over the next 5 FX days.
- Currencies: the 8-currency index return over the next 5 days.

## Tests (one-sided; Holm across 2)

- **H1 gold:** the regression of the next-5-day gold return on A and the prior-5-day gold return. The A coefficient < 0, HAC (10 lags).
- **H2 currencies:** relative attention (A_c − the cross-sectional mean). Mean daily Spearman IC with the next-5-day index return < 0, Newey-West (10 lags).

**Pass:** Holm p < .05, the sign negative in at least 4 of the 6 years 2015-2020 (2015 is a half year), and the decay gate (the 2019 + 2020 sum in the predicted direction).

**Reported:**
- dose (A > 2 days vs the rest);
- a trade: gold short for 5 days when A > 2, net of the spread + $0.07/oz;
- per currency;
- the same-day correlation of attention with \|return\| (a positive control: attention should rise on big-move days).

**Power:** about 1,350 days; the 5-day overlap gives about 270 independent periods. Modest: a fail is "not shown at this n".

## No rescue

The windows (60), horizon (5) and threshold (2) are frozen.
