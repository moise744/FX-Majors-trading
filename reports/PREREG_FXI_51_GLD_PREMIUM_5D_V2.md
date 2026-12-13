# PRE-REGISTRATION FXI-51: the GLD premium → gold over the next 5 days, second one-shot test, V2 2024-2025 (2026-11-21)

**Origin:**
- FXI-49 printed a post-hoc 5-day result (2015-2020: +11.5 bp/z, t 2.13);
- **FXI-50 V1 2021-2023 PASS:** +6.33 bp/z (t 1.88, p .030), positive 3/3 years; the 5-day trade at \|z\| > 1.5 made +31 bp net (n 45, win 58%).

A post-hoc lead with a plausible but unproven mechanism (authorized-participant creation flow), so the anomaly rule applies: a **second held-out pass** is required. Written before any 2024+ premium value is loaded. V3 (2026) stays sealed.

## Rules (frozen; `scripts/fxi_50_gld_premium_5d_v1.py` logic, years 2024-2025, warm-up from late 2023 as a baseline only)

- **Primary:** the z coefficient > 0, HAC (10 lags), one-sided p < .05.
- **Also required:** positive in both years.
- **Reported:** the non-overlapping 5-day trade at \|z\| > 1.5, net.

**Power:** about 500 days. At the V1 size, the expected t is about 1.5, so power is about 0.45. A fail is "not shown".

## Interpretation

- **Pass:** two held-out passes, so **SUPPORTED (statistical)**. Next: an engineering study (entry time, holding, costs at real brokers, gold CFD contract size), then a forward test before any money.
- **Fail:** one held-out pass only; a forward test (F9).

V2 is spent for this family after this run.
