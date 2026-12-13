# PRE-REGISTRATION FXI-15: does the first 5-minute FOMC reaction continue or reverse over the next hour? (2015-2020 discovery) (2026-11-21)

Written after FXD-1 (only about a third of the FOMC hour's extra movement is done by minute 5) and a count only: 47 scheduled FOMC statements 2015-2020, all at 14:00 New York. No price has been joined in this direction. New family. V1/V2 untouched.

**Prior evidence (a clue, not confirmation):** the MNQ programme found US equities fading the 14:00 knee-jerk after the 14:30 press conference in 2020-2025, but not in 2012-2019 (MNQ RESEARCH_RULES.md v23.59, two-era fail). FX and gold have not been tested.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Statistical | Does the sign of the 14:00-14:05 move predict the 14:05-15:00 move (continuation), or the opposite (reversal)? |
| Economic | Continuation: the statement is digested over time, and the press conference adds detail in the same direction. Reversal: the knee-jerk overshoots and is corrected when the Chair explains |
| Counterparty | Fast traders and algorithms that react to headline words; slower real-money flows that follow |
| What makes them wrong | Continuation: under-reaction. Reversal: over-reaction |
| Execution | Entry at 14:05 at the real ask/bid, exit 15:00 |
| Prediction a noise pattern would not make | The same sign in USD and gold; stable across years |

## Data and measures (frozen)

- **Events:** the 47 scheduled FOMC statements 2015-2020 (14:00 New York).
- **Prices:** the USD index (mean of the 7 USD-signed majors) and gold (validated), via `detector.prepare`, last valid value within 4 minutes; 2015-2020 only (asserted).
- **First move:** m = log price(14:05) − log price(13:59).
- **Rest of the hour:** w = log price(15:00) − log price(14:05).

## Tests (two-sided; Holm across the 2 instruments)

- **T-USD:** Spearman(m, w) ≠ 0.
- **T-gold:** Spearman(m, w) ≠ 0.

**Pass:** Holm p < .05 and the same sign in at least 4 of 6 years (years with at least 4 events; with 8 meetings a year, every year is evaluable).

**Reported:**
- the trade: follow (if ρ > 0) or fade (if ρ < 0) the first move at 14:05, exit 15:00, on EURUSD (for USD) and on gold, with the real spread; net per trade by year;
- press-conference meetings vs non-press meetings (before 2019 only every other meeting had one);
- a placebo: the same statistic at 14:00 on non-FOMC Wednesdays, ±8 weeks.

**Power:** n 47; ρ 0.3 → 0.66, ρ 0.4 → 0.86. A fail is "not shown at this n", not "absent".

## Interpretation (stated now)

- **Pass:** the FOMC first move carries information about the rest of the hour. Next: V1 (2021-2023), then an engineering study (entry timing, stops) before any money.
- **Fail:** the remaining FOMC movement after minute 5 is directionless from the first move's perspective (a risk event only).

## No rescue

Windows, instruments, test and pass rule are fixed. Other windows (e.g. after 14:30) are a new ID.
