# PREREG FXR-24: the "independent evidence" book (owner 2026-12-11: "then go")

Written before the combined numbers were computed. Engineering on inspected periods, so it is DESCRIPTIVE: every
component's 2020-2025 data has already been looked at; only a forward record is a real test. Owner approved
combining for this study (their earlier "don't combine", 2026-10-18, is lifted here by "then go").

## Components (frozen rules, each passed an unseen-period test before)
1. **Silver / GLD premium (FXI-67):** trades from `reports/phase4/fxeng_6_gld_premium_silver_engineering_trades.csv`
   (FXENG-6, full retail costs incl. financing), P&L booked on the exit day (entry date + 7 calendar days).
2. **MNQ US-open continuation (ODM1-T):** trades from `MNQ-Futures-trading/reports/odm1t_calendar.json` (Databento),
   net R per trade.
3. **Japan-holiday morning (FXI-60):** short USD/JPY 07:00 → 09:55 JST on Japanese weekday holidays; costs = half the
   real Dukascopy spread at entry and at exit + 0.70 bp commission.
- Excluded, with reasons: release anchoring (no tradable reaction: Business Inventories does not move FX);
  central-bank surprise drift (failed its own bar in FXR-15, and its 2017-2025 check years stay closed).

## Units and sizing
Each trade is expressed in "risk units": P&L / that component's per-trade standard deviation measured BEFORE 2020
(silver 2006-2019, Japan 2015-2019). ODM1-T has no pre-2020 Databento data, so its unit is 1 R (its stop), and its
sd in R is reported. Each unit = $15 of risk. Common period: 2020-07 → 2025-12 (ODM1-T starts July 2020).

## Reported (no pass/fail; descriptive)
Per component and for the equal-unit book: trades/yr, mean units per trade, $ per year at $15 per unit, winning
months %, worst month, max drawdown, yearly totals, monthly P&L correlations, monthly Sharpe. The question: is the
book steadier than each component alone (higher monthly Sharpe, fewer losing months, smaller drawdown relative to
profit)? Whatever it shows, deployment would still need the forward record.
