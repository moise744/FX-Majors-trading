# PRE-REGISTRATION FXF-5: strong first reaction to 08:30 US releases -> follow-through (participation, §11), two-era discovery

Written 2026-10-07 BEFORE computing. New family: it uses the market's own first reaction, not the rejected FXC-1 state, and it has never touched 2015-2019 or 2024-2025.

## Hypothesis (participation link)
- A large first reaction means participants care about this release today (expectations moved).
- **Slow absorption:** institutions rebalance over hours, so a strong first move **continues** after the first minutes.
- **Alternative:** the first move overshoots and **reverses**.
- The test is two-sided in reporting; the **predicted sign is continuation (+)**.
- Related prior (disclosed): FXF-3 found claims follow-through by surprise sign was weak (-0.10, n.s.). The earlier FX program's consensus-free release reactions were null for next-day direction. Low prior.

## Events and data (PIT)
- **Events:** every US 08:30 ET release day in the owned calendars: initial jobless claims (ALFRED vintage dates, Thursdays), payrolls (`data/econ_calendar/nfp_release_dates.csv`) and CPI (`cpi_release_dates.csv`). One event per day.
- **USD index:** the mean signed return of the 7 USD pairs (`engine/usd_index.py`), 1-minute mids, median-spread fill for missing-ask days.
- **Reaction R:** USD index from 08:29 to 08:31 ET (bar closes, i.e. 08:29:59 -> 08:31:59). zR = R / sd(R over the prior 100 events) (causal).
- **Follow-through, entered one minute after the reaction is known:**
  - F1 = 08:32 -> 12:00 ET;
  - F2 = 08:32 -> 08:29 ET the next business day.

## Tests (family of 3; Holm on pooled discovery)
- **P1:** Spearman rho(zR, F1) > 0.
- **P2:** rho(zR, F2) > 0.
- **P3 trade:**
  - only if |zR| > 1, trade EURUSD in the reaction's direction (USD up -> sell EURUSD);
  - enter 08:32 at bid/ask, exit 12:00;
  - cost: measured spread with a 1.0-pip floor plus 1.0 pip of release slippage;
  - no swap (same day).
- **Placebo (falsification):** the same construction at 07:29-07:31 -> 07:32-12:00 on the same days (before the release) must show no comparable continuation.

## Two-era discovery bar (all required)
- **Data:** 2015-2019 AND 2020-2023 (four sub-periods 2015-17, 2018-19, 2020-21, 2022-23).
- P1 or P2 has the same (positive) sign in all four sub-periods, with pooled Holm p < .05.
- P3 net > 0 in all four sub-periods.
- **If it passes:** freeze, then a one-shot V1 2024-25 (after a power check).
- **If not:** NULL (or MARGINAL / REVERSAL noted descriptively, never traded without its own new pre-registration).
