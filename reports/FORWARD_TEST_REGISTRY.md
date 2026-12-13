# Forward test registry (the live record, set F)

Every hypothesis waiting for forward data, with its frozen rule, checkpoints and the data it needs. **Nothing is traded before a pass.**

| ID | Hypothesis | Pre-registration | Starts | Checkpoints | Data needed |
|---|---|---|---|---|---|
| F1 | Gotobi pre-fix USD bid (USDJPY 07:00 → 09:55 JST) | `PREREG_FORWARD_F1_GOTOBI.md` | 2026-12-01 | 12 mo (α .01, futility) · 24 mo (α .045) | USDJPY minute prices (Dukascopy + FXCM) |
| F2 | Home-hours weakness: EUR (09-17 Frankfurt), NZD (10-16 Auckland) | `PREREG_FORWARD_F2_HOME_HOURS_EUR_NZD.md` | 2026-12-01 | 12 mo (α .01) · 24 mo (α .04) | 7 USD majors minute prices |
| F5 | EURGBP 20-day mean reversion (fade a 120-day stretch) | `PREREG_FORWARD_F5_EURGBP_REVERSION.md` | 2026-12-01 | 24 mo (α .02) · 36 mo (α .03) | EURUSD + GBPUSD minute prices |
| F6 | Mean reversion in turbulent regimes, 7 majors (fade a 120-day stretch when 60-day vol ≥ its 1-year median) | `PREREG_FORWARD_F6_TURBULENT_MEAN_REVERSION.md` | 2026-12-01 | 24 mo (α .02) · 48 mo (α .03) | 7 USD majors minute prices |
| F7 | The dollar weakens in the 24 h before scheduled FOMC decisions (USD index vs the placebo window) | `PREREG_FORWARD_F7_PRE_FOMC_USD.md` | 2026-12-01 | about 24 events (Dec 2029, α .02, futility) · about 40 (Dec 2031, α .04) | 7 USD majors minute prices + Fed calendar |
| F8 | The euro strengthens in the 24 h before ECB decisions (EUR index vs the placebo window) | `PREREG_FORWARD_F8_PRE_ECB_EUR.md` | 2026-12-01 | about 24 events (2030, α .02, futility) · about 40 (2032, α .04) | 7 USD majors minute prices + ECB schedule |
| F9 | GLD 4:15 pm premium z → gold next 5 days (positive) | `PREREG_FORWARD_F9_GLD_PREMIUM.md` | 2026-12-01 | about 500 days (Dec 2028, α .02, futility) · about 1,000 (Dec 2030, α .04) | GLD archive XLSX + gold minute prices |
| F10 | USD/JPY falls 07:00 → 09:55 JST on Japanese weekday holidays (vs ordinary days) | `PREREG_FORWARD_F10_JAPAN_HOLIDAY_MORNING.md` | 2026-12-01 | about 30 holidays (about 2 years, α .02, futility) · about 60 (about 4 years, α .04) | USDJPY minute prices |
| F11 | GLD 4:15 pm premium z → SILVER next 5 days (positive) — SUPPORTED on discovery + held-out | `PREREG_FORWARD_F11_GLD_PREMIUM_SILVER.md` | 2026-12-01 | about 500 days (Dec 2028, α .05, futility) · about 1,000 (Dec 2030, α .05) | GLD archive XLSX + silver minute prices |
| F12 | GLD 4:15 pm premium z → AUD/USD next 5 days (positive) — discovery + weak held-out pass | `PREREG_FORWARD_F12_GLD_PREMIUM_AUD.md` | 2026-12-01 | about 500 days (Dec 2028, α .05, futility) · about 1,000 (Dec 2030, α .05) | GLD archive + AUDUSD prices |
| F3 (to write when n allows) | ECB speech tone → euro direction, now with real times | FXI-10 T2 hint | ECB feed with times since 2026-11-14 | when about 60 policy speeches have been captured | ECB press feed + weekly schedule (collected), minute prices |
| F4 (to write when n allows) | Fed Chair tone → USD / gold direction | FXI-8 / FXI-13 hints | Fed calendar since 2026-11-20 | when about 30 Chair policy events have been captured | Fed calendar + speech texts (collected), minute prices |

## How the forward prices are obtained

The collector stores **information** (texts, calendars, releases), not prices. At each checkpoint, download the minute prices for the forward period with the existing downloader (`downloader/main.py`, Dukascopy) and the FXCM fetcher (`scripts/fetch_fxcm_second_source.py`, extended to the new years). Then run the pre-registered script unchanged. **The 2026 historical set (V3, January to November 2026) stays sealed**; forward tests start 2026-12-01.

## Reminders

- A forward test is judged **only** at its checkpoints (no peeking in between; alpha is pre-spent).
- F3 and F4 must be pre-registered (counts only) **before** their first look at outcomes.
