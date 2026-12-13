# PRE-REGISTRATION FXF-12: anticipate US payrolls from accumulated jobless claims, enter BEFORE the release (§8.1), two-era

Written 2026-10-08 BEFORE computing. Same trade mechanics as FXF-11, so the §8.1 idea is tested on a second release type.

## Information state (PIT)
- Initial jobless claims first prints (ALFRED vintages), Thursday 08:30 ET.
- **C_now** = the mean of the last 4 first prints released **before** the payrolls day.
- **C_prev** = the mean of the last 4 first prints released before the **previous** payrolls day.
- **Signal A** = -ln(C_now / C_prev). Claims falling over the month -> A > 0 -> expect a strong payrolls report -> **USD up** (sell EURUSD).
- Every release is traded by sign(A), with no threshold. Descriptive: |z(A)| > 1 (z over the prior 24 releases).

## Trade (identical to FXF-11)
- EURUSD, entry 08:00 ET on payrolls day, exit 09:00 ET.
- 15-pip stop: fills at that minute's worst price if breached at 08:30/08:31, otherwise at the stop plus 0.5 pip.
- Costs: measured spreads (round-trip floor 1.0) plus 0.5 pip. Reported with and without the stop.

## Diagnostics
- **Hit rate:** sign(A) vs the USD index 08:29 -> 08:35 (chance 50%).
- **Pre-release drift (descriptive):** the prior day 16:00 -> 08:29.

## Two-era pass bar (payrolls 2015-2019 and 2020-2023)
- Net (with stop) > 0 in all four sub-periods, with pooled one-sided p < .05.
- Hit rate > 50% in both eras.
- 2024-25 is untouched.
- **Disclosed:** COVID months (2020-04..2020-07) are kept, since nothing is removed, but are also shown excluded (descriptive).
