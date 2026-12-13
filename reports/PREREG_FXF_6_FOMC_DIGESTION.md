# PRE-REGISTRATION FXF-6: Fed decision days -> does the USD keep digesting the decision after the press conference? (two-era discovery)

Written 2026-10-07 BEFORE computing. New family (central-bank events, §7 links 3-6).

## Hypothesis
- Fed statements and press conferences are long and nuanced; participants revise rate paths over hours.
- **Slow digestion:** the USD move from the statement to the close (14:00 -> 15:59) continues over the next day(s).
- **Alternative (descriptive):** the first knee-jerk 14:00-14:05 reverses by the close (the MNQ "whipsaw" was 2020s-only on equities).
- **Low power is disclosed:** about 8 events per year, 71 in 2015-2023.

## Data
- Scheduled FOMC statement dates (`data/events/fomc_meeting_dates.csv`; emergency meetings are not included); statement at 14:00 ET.
- USD index = the 7-pair mean signed return (`engine/usd_index.py`).

## Tests (family of 3; pooled Holm)
- D = USD index 13:59 -> 15:59 (statement plus press conference). zD = D / sd(D over the prior 16 meetings) (causal).
- **Q1:** rho(zD, USD 16:01 -> next day 16:00) > 0 (continuation).
- **Q2:** rho(zD, USD 16:01 -> +3 business days 16:00) > 0.
- **Q3 trade:**
  - only if |zD| > 1, trade EURUSD in D's direction (USD up -> sell);
  - enter 16:05 ET, exit the next day 16:00 ET;
  - cost: measured spread with a 1.0-pip floor;
  - swap: 1 night (policy differential known at entry minus a 1%/yr markup).
- **Descriptive:** knee-jerk K = 13:59 -> 14:05 vs the rest 14:05 -> 15:59 (does the first move reverse?).

## Two-era bar
- Q1 or Q2 has the positive sign in all four sub-periods (2015-17, 2018-19, 2020-21, 2022-23), with pooled Holm p < .05.
- Q3 net > 0 in all four.
- 2024-25 stays untouched for a later one-shot.
