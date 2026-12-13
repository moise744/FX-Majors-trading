# PREREG FXF-15: FX forced-flow map (fixes, option cut, session open), two-era

**Written 2026-10-12, before any data was joined.**

**Motivation:** on MNQ the cash-equity auctions leave traces: the opening auction continues (ODM1); the closing auction reverses overnight (OER1). FX has its own fixed-clock forced flows. None of these was tested before (the London 4pm fix reversal was tested in MACRO-20 and is not repeated).

**Data:**
- Dukascopy 1-minute bid + spread: USDJPY, EURUSD, GBPUSD.
- Two-era discovery, sub-periods 2015-17, 2018-19, 2020-21, 2022-23.
- **2024-25 (V1) untouched; 2026 sealed.**
- Times: the local clock of each fix, converted with timezone libraries.

## Tests
| ID | Pair | Day set | Signal / direction | Entry → exit |
|---|---|---|---|---|
| F1 | USDJPY | **Gotobi days** (5th, 10th, 15th, 20th, 25th, last business day; weekend → previous Friday; Japanese holidays not modelled, disclosed) | Fixed: **long** (importers buy USD before the fix) | 09:00 → 09:55 JST |
| F2 | USDJPY | Gotobi days | Fixed: **short** (post-fix unwind) | 09:56 → 11:00 JST |
| F3 | USDJPY | All days | Fade the 09:45 → 09:55 JST move | 09:56 → 11:00 JST |
| F4 | EURUSD | All days | Fade the 14:05 → 14:15 CET move (ECB reference rate) | 14:16 → 15:15 CET |
| F5 | EURUSD | All days | Fade the 09:50 → 10:00 ET move (NY option cut) | 10:01 → 11:00 ET |
| F6 | USDJPY | All days | Same as F5 | Same as F5 |
| F7 | EURUSD | All days | Follow the 08:00-08:04 London move if \|move\| is in the causal top tercile (prior 250 days) | 08:05 → 12:00 London |
| F8 | GBPUSD | All days | Same as F7 | Same as F7 |

**Rules for all tests:**
- F3-F6 trade only when \|window move\| is in the causal top tercile (prior 250 days).
- Entry at the stated minute's open (one-minute delay after the window).
- Long pays the ask; exits at the side traded (bid + spread).

**Costs** (the RESEARCH_RULES.md §16 all-in defaults; Dukascopy spreads are tighter, so these are conservative): EURUSD 1.0, USDJPY 1.2, GBPUSD 1.5 pips round trip.

## Pass criteria (per test; Holm across the 8)
- **F1, F2:** one-sided mean net > 0 and positive in all 4 sub-periods, compared with the same window on non-gotobi days (the difference must also be positive).
- **F3-F8:** net > 0 in all 4 sub-periods, Holm one-sided p < .05, and above the 95th percentile of 1,000 random-direction placebos.

**If a test passes:** freeze it unchanged, then one-shot V1 (2024-25) per the §13 power check.

**No rescue:** windows, thresholds and day sets are fixed now.
