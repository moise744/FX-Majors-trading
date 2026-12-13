# PRE-REGISTRATION FXF-11: anticipate US CPI from the accumulated nowcast, enter BEFORE the release, with a realistic stop (RESEARCH_RULES.md §8.1), two-era

Written 2026-10-08 BEFORE computing.

## Information state (PIT)
- The Cleveland Fed daily CPI nowcast (headline, month-over-month).
- The **last nowcast value dated before the release day** (published about 10:00 ET daily), from the archived nowcast path (`data/prerelease/cleveland_nowcast/`).
- The previous month's actual first print (released a month earlier).

## Anticipation signal
- A = nowcast(the day before release) - previous month's first print, i.e. the nowcast says inflation is accelerating (A > 0) or slowing.
- **A > 0** -> expect a hotter CPI -> hawkish -> **USD up** (sell EURUSD). **A < 0** -> USD down.
- No threshold, no fitting: every release is traded in the direction of sign(A).
- **Descriptive:** the same with |z(A)| > 1 (z over the prior 24 releases).

## Trade (EURUSD, 1-minute bid + spread)
- **Entry:** 08:00 ET on the release day (30 min before 08:30) at the bid (sell) or ask (buy).
- **Exit:** 09:00 ET, or the stop.
- **Stop:** 15 pips.
  - If breached in the 08:30 or 08:31 minute (the release), it fills at that minute's worst price (gap/slippage).
  - Otherwise it fills at the stop level plus 0.5 pip slippage.
- **Costs:** measured spreads (round-trip floor 1.0 pip) plus 0.5 pip commission.
- **Reported:** with the stop (primary) and without it.

## Diagnostics
- **Hit rate:** sign(A) vs the release-window move (USD index 08:29 -> 08:35). This is the key "did our anticipation beat the market's expectation" measure; chance = 50%.
- **Pre-release drift (descriptive):** the USD move from 16:00 ET the previous day to 08:29 on the release day, vs sign(A).

## Two-era pass bar (CPI releases 2015-2019 and 2020-2023)
- Net (with stop) > 0 in all four sub-periods (2015-17, 2018-19, 2020-21, 2022-23), with pooled one-sided p < .05.
- Hit rate > 50% in both eras.
- 2024-25 is untouched.
- **Low power disclosed:** about 12 releases a year.
