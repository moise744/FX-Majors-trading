# PRE-REGISTRATION FXD-1: the speed-of-pricing map (descriptive), 2015-2020 (2026-11-21)

Descriptive study, no pass/fail. Its job is to answer, for every validated event type: **how much of the reaction is still left after a realistic retail reaction time (5-15 minutes)?** All data used has been validated (6.32, 6.41, 6.53, GDT 6.51). Discovery years 2015-2020 only; held-out years are not touched.

## Events (as in their studies)

| Event | Source | Signal (directional measure) | Instruments |
|---|---|---|---|
| US data releases | FXI-14 net surprise S | S (USD-signed) | USD index, gold |
| Fed policy speeches (Governors/Vice Chairs) | FXI-7b set (P ≥ 10, high-importance exclusion) | none (activity only) | USD index, gold |
| Fed Chair policy speeches + testimony | FXI-8 set | none | USD index, gold |
| FOMC decisions | owned dates, 14:00 New York | none | USD index, gold |
| GDT dairy auction results | FXI-12 results time t_r | c (index % change) | NZD index |

## Measures (frozen)

- **Prices:**
  - USD index = the mean over the 7 majors of the USD-signed log mid;
  - gold = log mid;
  - NZD index (`ccy_index`);
  - minutes valid per `detector.prepare`; the last valid value within 4 minutes is used.
- **Reaction to minute k:** r_k = price(t + k) − price(t − 1), for k ∈ {1, 2, 5, 15, 30, 60}, where t is the event minute.
- **Activity share (all events):** A_k = (mean r_k² at events − mean r_k² at controls) / (the same at k = 60). It is the share of the hour's **extra** squared move already done by minute k.
- **Direction share (events with a signal):** D_k = b_k / b₆₀, where b_k is the OLS slope of r_k on the standardised signal. It is the share of the hour's **directional** move already done by minute k.
- **Controls:** up to 6 per event: the same weekday and minute, ±8 weeks, no event of any listed type within ±2 h; seed 20261133.
- **Uncertainty:** bootstrap 1,000 resamples of events; 90% intervals.

## Reading (stated now)

- **Leftover after minute 5** = 1 − A₅ (activity) and 1 − D₅ (direction). An event type is **worth a direction study at retail speed** only if 1 − D₅ is clearly positive, with a 90% interval above about 0.25, i.e. at least a quarter of the directional move still to come.
- If the leftover is about 0, or negative (a give-back), the event is a pure risk/timing event.

## No rescue

Event sets, windows, measures and controls are fixed. Additional event types are a new ID.
