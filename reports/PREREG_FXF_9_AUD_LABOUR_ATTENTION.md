# PRE-REGISTRATION FXF-9: attention hypothesis: is a less-watched release in a thin session absorbed more slowly? (Australian Labour Force -> AUDUSD)

Written 2026-10-08 BEFORE joining the dates to prices.

## Hypothesis
- US releases are watched by everyone and priced within about a minute (FXF-3, FXF-5).
- A release in the thin Asian session (11:30 Sydney, with London and New York closed) may be absorbed more slowly: a strong first reaction **continues** into the afternoon and the London open.

## Data
- **Dates:** ABS Labour Force release dates, Dec-2019 to Dec-2023 reference months (49 releases, all Thursdays), from each ABS release page (`data/events/abs_labour_force_releases.csv`).
- **Release time:** 11:30 Australia/Sydney (DST-aware).
- **Price:** AUDUSD 1-minute mid (Dukascopy, median-spread fill).
- **Discovery:** 2020-2023 only (one era; 2015-19 dates live in an older ABS archive and would be fetched only if this is promising; 2024-25 untouched).

## Tests (family of 3; Holm)
- R = AUDUSD 11:29 -> 11:31 Sydney; zR = R / sd(R over the prior 12 releases) (causal, minimum 6).
- **A1:** rho(zR, 11:32 -> 16:00 Sydney) > 0 (rest of the Asian session).
- **A2:** rho(zR, 11:32 -> 08:30 London the same day, i.e. through the London open) > 0.
- **A3 trade:**
  - if |zR| > 1, follow the reaction in AUDUSD;
  - enter 11:32 Sydney at bid/ask, exit 16:00 Sydney;
  - cost: measured spread with a 1.3-pip floor plus 1 pip of slippage.
- **Placebo:** the same construction at 10:29-10:31 Sydney on the same Thursdays (no release).

## Pass bar
- A1 or A2 positive in both halves (2020-21, 2022-23), with Holm p < .05.
- A3 net > 0 in both halves.
- **Low power disclosed:** about 48 events.
