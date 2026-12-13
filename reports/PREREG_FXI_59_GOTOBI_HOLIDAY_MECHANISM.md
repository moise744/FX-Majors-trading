# PRE-REGISTRATION FXI-59: mechanism check for gotobi (F1): is the Tokyo-morning USD/JPY bid absent on Japanese weekday holidays (no Tokyo fix)? (2015-2020) (2026-11-21)

Written before any holiday-morning statistic has been computed. This is a **falsification / mechanism test** for the locked forward test F1 (FXI-20: USDJPY 07:00 → 09:55 JST rises on gotobi days; V1 same sign, half size). It is not an edge search. Its result never changes F1's frozen rule.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Mechanism | Japanese importers buy USD at the 09:55 JST Tokyo fix (bank fixing orders), concentrated on settlement days |
| Prediction | On Japanese **weekday holidays** (no Tokyo fix, banks closed) the 07:00 → 09:55 JST USD/JPY move is **not** above ordinary non-gotobi Tokyo business days |
| A failure of the mechanism | If holidays show the same morning bid as gotobi days, the effect is a clock/time-of-day effect, not fix demand |

## Definitions (frozen)

- **Prices:** USD/JPY Dukascopy 1-minute mids, validity; the level = the last valid mid within 20 minutes of 07:00 and 09:55 JST (the FXI-20 rule). 2015-2020.
- **Groups (weekdays only):**
  - HOL = Japanese public holidays (the `holidays` package, as in `engine/gotobi.py`);
  - GOTO = gotobi days;
  - ORD = other Tokyo business days.
- **Measure:** r = log(mid 09:55 / mid 07:00) in bp.

## Tests

- **T1:** mean r(HOL) < mean r(GOTO), one-sided Welch (the mechanism predicts the bid is missing on holidays).
- **Reported:**
  - HOL vs ORD (two-sided);
  - counts and per-year means;
  - FXCM second source.

**Interpretation:**
- **T1 p < .05** and HOL ≤ ORD: the fix-demand mechanism is supported (strengthens F1's prior).
- **Otherwise:** the mechanism is not shown (F1 continues unchanged, mechanism UNRESOLVED).

## No rescue

The groups and windows are frozen.
