# PREREG FXF-16: session-open momentum on FX majors with $10 fixed risk (owner request 2026-10-14)

**Written before running.**

**Owner:** "try FX, enter directly, risk below $10, aim for $10+ a day."

## Hypothesis
In the MNQ program, the opening-auction move continued for hours (ODM1, two-era pass), but only for the Nasdaq. Does the first 5 minutes after a major FX session open continue to that session's close?
- **Mechanism candidates:** order flow arriving at the session open, and fixing/hedging flows.
- **Staleness risk:** high; FX is the deepest market.
- **Not a repeat:**
  - FX_H1 (Asian-range level break, 15-60 minute horizons) and the London→NY alignment test: closed NULL;
  - MNQ v23.104: London-open momentum on MNQ failed. FX pairs have not been tested.

## Rule
| Item | London open | New York (US equity) open |
|---|---|---|
| Signal window | M = 08:00 → 08:04 London | M = 09:30 → 09:34 New York |
| Entry | 08:05 open | 09:35 open |
| Exit | 15:59 London close | 15:59 New York close |

- **Filter:** |M| above the causal 2/3 quantile of the prior 250 days (per pair and session); follow the direction of M.
- **Pairs:** EURUSD, GBPUSD, USDJPY, AUDUSD, NZDUSD, USDCAD, USDCHF.

**Exits (2):**
- X1: no stop, time exit.
- X2: the owner's structure. Stop R = 0.25 × the median daily range of the prior 20 days (causal). Once the trade reaches +1R, trail at the best close − 1R. The stop is checked first inside each bar; a stop gapped through fills at the bar open.

**Costs:**
- The buy side pays the bar spread (the data is bid with a spread column): longs enter at the ask; shorts exit at the ask.
- Plus 0.2 pip slippage per round trip.

**$10 sizing:** the position is sized so that 1R = $10, and results are reported in R and $.

## Sets
| Set | Period | Use |
|---|---|---|
| Independent era (V2) | 2015-2019 | Discovery, two-era design |
| Discovery | 2020-2023 | Discovery, two-era design |
| V1 | 2024-2025 | One shot, only for a frozen survivor |
| V3 | 2026 | Not loaded |

## Pass
**Tests (Holm across 4):** 2 sessions × 2 exits, each pooled over the 7 pairs.

A test passes only if all of these hold:
- mean net R > 0 in BOTH 2015-19 and 2020-23;
- one-sided p < .05 after Holm;
- it beats the 95th percentile of 200 random-direction placebos.

Per-pair results are descriptive only (28 cells).

**No rescue:** no other windows, horizons, thresholds or pairs after the results are seen.
