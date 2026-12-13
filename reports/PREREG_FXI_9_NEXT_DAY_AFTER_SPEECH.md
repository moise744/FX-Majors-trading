# PRE-REGISTRATION FXI-9: the next FX day after a Fed policy speech (2015-2020 discovery) (2026-11-20)

Written after counts only: 110 FX days in 2015-2020 hold at least one policy-relevant Fed speech that survives the FXI-7b exclusion. Nothing next-day has been computed. Review 2, step 3. New family (a different horizon from FXI-7); V1 and V2 are available once each for it.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Statistical | (a) Is the next FX day's USD range larger than matched days', beyond the speech day's own range? (b) Does the USD move of the speech hour continue or reverse over the next FX day? |
| Economic | Re-pricing of the rate path may take more than an hour (other officials, analysts' notes, the Asia/Europe sessions digesting) or overshoot and correct |
| Counterparty | Traders who treat the speech hour as the full reaction |
| What makes them wrong | Slow digestion (continuation) or an overshoot (reversal) |
| Execution | A next-day effect is easy to execute (hours of time), which is why it matters |
| Prediction a noise pattern would not make | A next-day range excess that is not explained by the speech day's range; or a stable sign between the speech-hour move and the next-day move |

## Data and definitions (frozen)

- **Events:** FX days (17:00 → 17:00 New York, `detector.fx_day`) in 2015-2020 with at least one policy-relevant (P ≥ 10) speech by the Chair, a Vice Chair or a Governor that survives the FXI-7b exclusion (high-importance US calendar items + FOMC within [t − 2 h, t + 1 h]). If several speeches share a day, the **first** one sets the speech hour.
- **Day range:** for each of the 7 USD majors, log(high − low range of log mid over the FX day / `detector.daily_range_unit`), the causal median of the previous 20 FX days. Y = the mean over pairs with a valid day.
  - Y_next = the next FX day;
  - Y_same = the speech day.
- **Next-day scheduled load:** N_next = the number of high-importance US items + FOMC decisions on the next FX day (a control).
- **Speech-hour USD move:** u = the USD-signed mean log return over (t, t + 60 min] (FXI-7 construction).
- **Next-day USD move:** w = the USD-signed mean log return from the next FX day's start to its end (17:00 to 17:00 New York).
- **Controls:**
  - up to 6 per event: FX days with the same weekday within ±8 weeks;
  - no policy-relevant Fed speech on that day or the previous day;
  - both the day and the next day valid;
  - seed 20261125.
  - For each control, Y_next, Y_same and N_next are computed the same way.

## Tests (two-sided, because both persistence and calming down are plausible; Holm across T1-T2)

- **T1 (next-day activity):** OLS of (Y_next − Y_next,c) on (Y_same − Y_same,c) and (N_next − N_next,c), with a constant, robust SE. Test the constant ≠ 0.
- **T2 (next-day direction):** Spearman(u, w) over events ≠ 0. Positive means continuation, negative means reversal.

**Pass:** Holm p < .05 and the same sign in at least 4 of 6 years (years with ≥ 8 events).

**Power (stated now):** n about 105. For T2, ρ 0.25 has power about 0.8 (two-sided α .05); ρ 0.15 about 0.4.

## Interpretation (stated now)

- **T1 positive:** speeches leave the dollar more active into the next day (a risk input for the next session).
- **T1 negative:** the extra activity is used up within the speech day.
- **T2 passes:** the speech-hour move carries direction information for the next day. That is a direction lead worth a V1 test with these definitions frozen.
- **Both null:** the effect is confined to the hour.

## No rescue

Fixed: events, windows, controls, control variable, tests and pass rule.
