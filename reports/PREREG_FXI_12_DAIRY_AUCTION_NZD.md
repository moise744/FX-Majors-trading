# PRE-REGISTRATION FXI-12: Global Dairy Trade auction results and the New Zealand dollar, 2015-2020 discovery (2026-11-20)

Written before any GDT event has been joined to a price. Looked at so far:
- the GDT event list (277 consecutive events, numbers 140-416, May 2015 to November 2026, from GDT's public results store);
- the official start time: 12:00 UTC, stated on the GDT calendar in archived copies from 2016, 2018 and 2020 and today;
- that each event's summary carries its duration (the results are public at the close).

Durations are being fetched; no price has been touched. New information type: a commodity auction with a fixed schedule and a built-in direction. New family. V1 and V2 are available once each.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Statistical | Does the GDT price-index change predict the NZD's move in the hour after the results are public, and is the NZD more active then? |
| Economic | Dairy is New Zealand's largest export; GDT prices feed the farm-gate milk price, export income and the terms of trade, and so RBNZ expectations. A rise is NZD-positive |
| Counterparty | Traders holding NZD into the result, and liquidity providers quoting through it |
| What makes them wrong | A result different from what was priced (consensus from NZX dairy futures is not owned, so the raw change is the signal) |
| Execution | The result is public at the close; the test window starts 5 minutes after the computed close, to leave room for publication and reaction time |
| Prediction a noise pattern would not make | The NZD (own currency) reacts in the result's direction, the AUD (similar commodity currency, little dairy) much less, and only after the result time |

## Data and timing (frozen)

- **Events:** GDT Trading Events with a date in 2015-05-19 → 2020-12-31 (GDT Pulse auctions excluded).
  - The change c = PriceIndexPercentageChange (the % change of the GDT Price Index from the previous event).
- **Results time:** t_r = event date 12:00 UTC + EventDuration (event summary), rounded up to the minute.
  - **Decision time:** t₀ = t_r + 5 minutes (a publication buffer).
  - If a duration is missing, the event is dropped.
- **Prices:** Dukascopy 1-minute mids, 7 USD majors, 2015-2020 only (asserted).
  - **NZD index** = the NZD's mean log value against the other 7 currencies (the FXI-11 construction, boundary-checked there).
  - The AUD index is built the same way.

## Tests (one-sided; Holm across T1-T2)

- **T1 (direction, tradable window):** Spearman(c, NZD-index log return from t₀ to t₀ + 60 min) > 0.
- **T2 (activity):** the log range of the NZD index over (t₀, t₀ + 60] minus the mean of up to 6 controls, regressed on the same difference for [t₀ − 60, t₀) (OLS constant > 0, robust SE). Controls: the same weekday and minute of day within ±8 weeks, not a GDT event day, valid; seed 20261130.
- **Falsification F1:** the same Spearman for the AUD index should be smaller than the NZD's. If ρ_AUD ≥ ρ_NZD, T1 is labelled "not NZD-specific" and does not pass.
- **Reported (not gates):**
  - the reaction including the first minutes (from 12:00 UTC to t₀ + 60), to show whether the information is priced before t₀;
  - the share of the move inside [t_r, t₀];
  - a simple trade: buy NZD (via NZDUSD, real spread) at t₀ if c > 0 and sell if c < 0, exit at t₀ + 60. Net pips per trade, win rate, by year, and with |c| ≥ 1% only.

**Pass:** Holm p < .05, the same sign in at least 4 of the 6 years (2015 partial: evaluable if ≥ 8 events), and F1 not triggered.

**Power:** about 130 events. For T1, ρ 0.2 → 0.87 and ρ 0.15 → 0.65.

## Interpretation (stated now)

- **T1 passes:** a scheduled, public, cheap signal with direction. Next: a V1 one-shot (2021-2023) with these rules frozen, then the second source (FXCM), then a trading engineering study.
- **T1 fails, but the "including the first minutes" reaction is strong:** the information is priced within minutes of the result (EXECUTION-LIMITED at retail speed).
- **Both fail:** dairy prices are already priced (NZX futures) or too small to move the NZD within the hour.

## No rescue

The start time, buffer, window, signal, index, controls, tests and pass rule are frozen.
