# PRE-REGISTRATION FXF-8: can an AUTOMATED entry capture the post-release move inside the first minute? (tick data, two-era discovery)

Written 2026-10-07 BEFORE any tick data was downloaded or seen (the fetcher had 0 files at the time of writing).
- **Motivation:** FXF-3 found the claims information priced within about 60 seconds at 1-minute resolution. This tests whether a realistic automated reaction **inside** that minute is profitable after real tick spreads.
- **Requirement if it passes:** automated execution (owner/broker decision).

## Events and data
- **Events:** US 08:30 ET release days (claims Thursdays, NFP, CPI), 2015-2023.
- **Data:** Dukascopy raw ticks (bid, ask, millisecond timestamps), EURUSD and USDJPY, the UTC hours around 08:30 NY.
- **Caveat:** these are Dukascopy liquidity quotes; a retail broker's news-time spreads and slippage can be worse.

## Rule (one primary specification, fixed now)
- **Reference:** the last mid before 08:30:00.000 NY.
- **Signal at t = 08:30:00 + Δ:** the mid move since the reference; trade only if |move| ≥ 3 pips (both pairs), in the move's direction (momentum).
- **Primary specification:**
  - Δ = 5 s; latency 500 ms;
  - entry at the first tick at or after t + 0.5 s, buying at the ask or selling at the bid;
  - exit at the first tick at or after 08:31:00 (60 s), at the bid or ask.
- **Costs:**
  - actual tick spreads (entry and exit);
  - plus 0.5 pip commission per round trip (ECN-style);
  - plus a slippage stress of 1 pip (reported with and without).

## Descriptive capturability curve (not pass criteria)
- Δ ∈ {1, 2, 5, 10, 30} s and exits at 60 s / 300 s; net pips per event.
- The spread profile: median spread at 08:29:50, +1 s, +5 s, +30 s, +60 s.

## Pass bar (two-era)
For the primary specification, pooled EURUSD + USDJPY:
- net (with the 1-pip stress) > 0 in all four sub-periods (2015-17, 2018-19, 2020-21, 2022-23);
- pooled one-sided p < .05.

Otherwise NULL or EXECUTION-LIMITED (e.g. positive only before stress, or only at Δ ≤ 1 s).

**2024-25 untouched** for a one-shot confirmation if it passes.

## Addendum 2026-10-08 (before any outcome was computed; only `--coverage` counts had been run)
- **Data scope:** only the UTC hour containing 08:30 New York is needed, since the rule exits by 08:35 at the latest. The second hour is no longer fetched.
- **Fetch order:** a fixed random order (seed 7) across all events and both pairs, so that a partial download is a balanced sample of all years.
- **When to run:** once at least 60% of release days in **every** sub-period (2015-17, 2018-19, 2020-21, 2022-23) have tick files for the pair. The run uses all events available at that moment. Coverage is reported and the analysis is not repeated later on more data (one look at discovery). If coverage never reaches 60%, the test is reported as DATA-LIMITED.
