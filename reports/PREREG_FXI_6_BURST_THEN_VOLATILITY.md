# PRE-REGISTRATION FXI-6: does a fresh news burst predict higher volatility in the next 2 hours? (2026-11-19)

Written **before** any price has been joined to a GDELT burst time in this direction. What is already known is FXI-3 (RESEARCH_RULES.md 6.34): big S2 swings had a burst in the 2 h before them a little more often than matched quiet windows (58.6% vs 53.3%). That study conditioned on the movement (looked backwards). §18.3 requires such a pattern to be turned into an **event rule applied to all events**. This study does that, on discovery data 2015-2020 only. V1 (2021-2023) is **not** spent: power for a direct V1 replication of FXI-3 T2 was about 0.48 at the full effect and 0.16 at half (normal approximation, ~400 swings), below the §18.2 power-first rule.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Statistical | After a fresh burst of news about one of a pair's economies, is the pair's 2-hour range larger than usual for that time of day, beyond what recent volatility already predicts? |
| Economic | Unscheduled news changes risk and rate expectations; re-pricing takes time as participants read, decide and execute |
| Counterparty | Option sellers and liquidity providers quoting "normal" volatility for the time of day; stop-loss holders whose stops get hit when the range widens |
| What makes them wrong | Volatility arriving that their time-of-day and recent-volatility estimates did not include |
| Execution | Not tested here. A pass would be a magnitude/state signal (e.g. for sizing, stop width, or a volatility trade), never a direction call (FXI-3 T5: tone gives no direction) |
| Prediction a noise pattern would not make | (a) The excess range is positive after controlling for the preceding 2 h volatility and the time of week. (b) It is not just scheduled releases: it survives when every burst within ±2 h of a known scheduled item is removed. (c) A placebo burst at the same slot 24 h later shows no such excess |

## Data and timing (frozen)

- **Prices:** Dukascopy 1-minute bid + spread, mid = bid + spread/2 (`engine.movements.detector.prepare`), the 7 USD majors, **2015-01-01 to 2020-12-31 only** (the code asserts no bar ≥ 2021-01-01).
- **News:** `data/gdelt/agg_*.parquet` through `engine.movements.news.intensity_table` (unchanged; I = log2((n+1)/(baseline+1)), 28-day same-slot causal median; regions as in FXI-3: AUD and NZD include CN).
- **Decision times t:** the first_known time of each processed GDELT file (file time + 15 min), 2015-03-20 to 2020-12-31. A decision time is usable only if the pair has valid minutes (not rollover, weekend or frozen) for at least 100 of the 120 minutes before t and 100 of the 120 minutes after t.
- **Burst at t:** any of the pair's regions has I ≥ 1 in the file whose first_known = t.
- **Fresh burst (the event), E = 1:** a burst at t with no burst for the pair at any first_known in [t − 2 h, t). All other usable t have E = 0 (including non-fresh bursts, which are kept as E = 0 so the comparison is with all other times).
- **Outcome Y(t):** log of the mid range (max − min of minute highs/lows of mid, using close-based mid) over (t, t + 120 min], divided by the causal expected range: the median of the same quantity at the same New York 15-minute slot over the previous 60 usable FX days for that pair.
- **Control V(t):** the same log-ratio over [t − 120 min, t) (volatility persistence baseline, §18.2).
- **Time of week:** dummies for weekday × New York hour.

## Tests (per pair; results never pooled)

- **T1 (main):** OLS, Y = β·E + γ·V + time-of-week dummies; standard errors clustered by FX day. One-sided test of β > 0. A pair passes if Holm (across the 7 pairs) p < .05 **and** β > 0 in at least 4 of the 6 years (year-by-year re-estimation).
- **T2 (not just scheduled):** the same as T1 after removing every t (event or not) within ±2 h of a scheduled item for the pair's regions in the item store: first prints of kind `first_print` and `decision` (US calendar actuals, ALFRED, ONS, StatCan, central-bank decisions including the manual import, MoF interventions). A pair passes on the same rule. Disclosed limit: non-US release times outside these files (e.g. euro-area, Japanese, Australian data) are not in the store, so T2 removes only the scheduled items we hold.
- **T3 (placebo):** the same as T1 with E replaced by E shifted to t + 24 h (the same slot next day; times without a valid shifted counterpart dropped). Expected: β_placebo near 0. A pair is **falsified** if β_placebo ≥ half of its T1 β.

**Family claim (pass):** at least 4 of 7 pairs pass T1, **and** at least 4 of 7 pass T2, **and** no more than 2 of the T1-passing pairs are falsified by T3.

**Reporting:** β as a percentage of extra range (exp(β) − 1), per pair and per year; event counts; γ; the share of fresh bursts by region.

## Interpretation (stated now)

- **Family pass:** a fresh news burst is followed by more volatility than time of day and recent volatility predict. Next: a V1 (2021-2023) one-shot test with these definitions frozen, after a power estimate from the discovery effect, plus forward collection.
- **T1 passes but T2 fails:** the effect is scheduled releases seen through GDELT, already known.
- **T1 fails:** FXI-3 T2 was a backward-looking selection effect; GDELT bursts carry no forward volatility information beyond what is known from recent volatility.

## Limits

- GDELT coding is noisy and can lag the event.
- The scheduled-item list is incomplete outside the US, UK, Canada, central banks and the MoF.
- This is discovery evidence only.
- Overlapping 2-hour windows are handled by day clustering, not removed.

## No rescue

The burst threshold, freshness window, horizon, baseline lengths, regions, tests and pass rule are fixed here. Any change is a new study ID.
