# What has already been tested on EURUSD and USDJPY (inventory for the v5.0 FXE program), 2026-11-09

Purpose: RESEARCH_RULES.md §23 rule 4. Every new FXE study is checked against this list first. About 200 earlier tests exist across four programs. Almost all are NULL, cost-rejected or era-specific. The few positives are magnitude (how much), not direction.

## 1. Pre-v18 FX & XAU track, Phase 5 (archived: `../MNQ-Futures-trading/reports/archive/pre_v18_fxgold_macro/`)
Mostly **daily** "does X yesterday predict the pair's return" tests, development 2008-21, validation 2022-24.

| Family | EURUSD hypotheses | USDJPY hypotheses | Outcome (summary) |
|---|---|---|---|
| US yields (10y, 2y, real 10y, curve slope) | A, B, AA, V | A, B, CC, DD (pooled) | Null or explained by contemporaneous moves |
| Risk sentiment (VIX, equities, AAII, credit) | C, I, N, Y, Z | C (VIX up -> USDJPY **up**, wrong sign vs the safe-haven story), AA, BB, FF | Null; the "yen safe haven" story fails on average |
| Dollar momentum (broad index, AFE index) | R, GG, BB | F | Null |
| Commodities (oil, gold) | O, G | D | Null |
| US macro releases as daily state (claims, sentiment, retail sales, housing, JOLTS, CFNAI, trade balance) | CC, DD, EE, FF, HH, KK, JJ | EE, HH, II, JJ (pooled) | Null |
| Release / meeting **magnitude** (FOMC tiers, NFP, CPI days) | E, F, J, M, Q, II | I, GG, and USD/JPY-I / UU | **SUPPORTED (magnitude only):** FOMC SEP meetings and release days are more volatile. No direction |
| CFTC positioning (leveraged, tail-only, flow) | D, P, U | G, H | Null (unconditional contrarian or trend) |
| Calendar (Monday, Turnaround Tuesday, April, turn of month, election year, monthly pivots) | K, L, S, T, W, X | E | Null |
| Extreme single-day move reversal | H | (FX_H43) | Null or cost-rejected |
| Relative economic strength (Germany vs US) | OO | - | Null |
| Others (LL, MM, NN; JJ-SS) | various | various | See the files; no direction survivor |

## 2. FX_H1-H53 quantitative price patterns (`reports/RESEARCH_LEDGER.md`; mostly EURUSD, GBPUSD, some USDJPY)
- **Session structure:** Asian-range breakout at London (H1), London-range broken at the NY open (H23, H41, H42), London -> NY direction (H10), Tokyo drift (H45: statistical pass, **cost-rejected**), Tokyo -> London momentum (H46).
- **Levels:** prior-day high/low acceptance vs rejection (H4), prior-week breakout (H12), **round numbers** (H13: tiny real edge, below cost).
- **Daily candles and streaks:** lag-1 (H9, H15), streaks (H18), inside/outside/pin/NR7 days (H20-H22, H24), Turnaround Tuesday (H25), weekday (H11), weekend gap fill (H16).
- **Extreme-move reversal:** H2, H3, H14, H26, H30, H39, H40, H43 (USDJPY): reversal real in places, **cost-rejected**.
- **Microstructure on 1-minute bars:** VWAP deviation (H48), 5-minute streak reversal (H49: the cleanest two-gate pass, **cost-rejected**, also on USDJPY), spread-spike direction (H50, H51: cost-rejected), clustering (H52: **volatility forecast PROMISING, magnitude only**), spread level (H53).
- **Cross-market daily leads:** DXY (H29), 2y yield (H33: artifact of contemporaneous correlation), DAX (H34), VIX term structure (H35), credit spreads (H37), EPU (H32), pre-FOMC drift (H31), COT (H27, H28, H38).
- **Volatility (magnitude):** compression -> expansion (H5, H47), mean reversion (H6), range persistence (H17), cross-pair spillover (H36).

## 3. MACRO-1..32 (`reports/macro_fundamental/`)
Policy state, 2y expectation states, curve, inflation, labour, PPP/REER valuation, commodity states and state-vs-price gaps, consensus-free release reactions (MACRO-17), **month-end hedge rebalancing and the London 4pm fix (MACRO-20: development pass, validation fail; the fix itself shows no reversal)**, Fed-regime splits, classic factors (carry, momentum, value) across eras, adaptive allocation, the wide universe. **Only cost-surviving positive: a small G10 carry premium (about 1-2%/yr, multi-week).**

## 4. FXF-1..19 (RESEARCH_RULES.md v4.x)
Japan MoF weekly flows -> USDJPY (FXF-1, null); SNB (FXF-2); US claims surprise (FXF-3: **real but priced within about 60 s**, EXECUTION-LIMITED); accumulated US early state (FXF-4 / FXC-1: 2020s only, rejected on 2015-19); first-reaction follow-through (FXF-5); FOMC and ECB digestion (FXF-6/7); first-minute tick capturability (FXF-8: not capturable at 0.5 s retail latency); AUD labour attention (FXF-9); sensitivity -> reaction size (FXF-10); CPI and NFP anticipation (FXF-11/12, and the owner bracket check FXF-13); Fed net liquidity (FXF-14, MARGINAL); **fixed-clock forced flows: gotobi Tokyo fix, ECB 14:15, NY 10:00 option cut, London open (FXF-15, null; gotobi decayed after 2017)**; session-open momentum at the owner's $10 risk (FXF-16, null); home-hours weakness (FXF-17); MNQ open and close -> FX (FXF-18/19, null).

## 5. What is NOT yet tested (the FXE starting points)
1. **Interactions** of positioning with a shock (crowded carry x risk shock), rather than positioning alone (Phase 5 D/G/H, FX_H27/28/39/40 tested positioning unconditionally or with extreme-move reversal).
2. **Bank of Japan decisions** (FOMC and ECB digestion were tested, the BoJ was not).
3. **US Treasury auction results -> USDJPY** (the MNQ v23.22 auction study found the information priced within a minute on MNQ; USDJPY is the rate-sensitive pair).
4. **Japanese fiscal-year / half-year end and other repatriation calendars** (only gotobi tested); low power.
5. **Path behaviour after forced flows**: stop-cascade signatures on ticks at round numbers and session extremes (FX_H13 measured crossings on bars only).
6. **Magnitude as a tool**: FX_H52 and the release-magnitude results are supported for volatility, so magnitude can choose *when* to trade and size, not direction.
7. A **forward/demo record** of anything that survives, on micro or nano lots.
