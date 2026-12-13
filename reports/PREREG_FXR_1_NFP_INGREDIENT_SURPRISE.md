# PRE-REGISTRATION FXR-1: do the US jobs report's "ingredients" predict its surprise, and can we be positioned before 08:30? (release-surprise program, step 2; discovery 2015-2020, one-shot V1 2021-2023) (2026-11-29)

**Owner's approach (2026-11-29):**
- collect the inputs forecasters use, day by day;
- form our own expectation;
- be in the market with a stop before the release;
- test on past data first;
- validate every source.

**Data validated today (6.167):**
- calendar actual = ALFRED first print, 119/120;
- consensus = genuine pre-release (4/4 independent checks).

Written before any FXR-1 statistic has been computed.

**Prior caution:** HV-FAMILY found nowcasts/ADP alone did not predict the surprise vs consensus. This test is broader (many ingredients, each as its own surprise vs its own consensus) and adds the trade.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Economic | Forecasters anchor on their own earlier numbers and under-react to the late-week ingredient surprises (ADP Wednesday, claims Thursday, ISM and Chicago at month start/end) |
| Counterparty | Traders positioned on the consensus; at 08:30 they must re-price |
| Prediction a noise pattern would not make | The ingredient-surprise score has the same sign as the NFP surprise, and USD/JPY moves with the NFP surprise after 08:30 |
| What makes us wrong | The consensus already includes the ingredients, so the score adds nothing |

## Data (all with first-known times before the release)

**Events:** NFP releases from the calendar items (`us_calendar_actual/consensus`), time = 08:30 New York (BLS schedule).
- **Discovery:** 2015-01 → 2020-12 (72 releases).
- **Check:** 2021-01 → 2023-12 (V1, 36 releases), one shot, only if discovery passes.

**Target:** S = actual − consensus, scaled by the sd of the prior 24 NFP surprises (causal).

**Ingredients** (each released after the previous NFP and before 08:25 on the release day; surprise = actual − its own consensus, scaled by the sd of its prior 24 surprises):

| Ingredient | Sign | Note |
|---|---|---|
| ADP employment change | + | |
| Initial jobless claims | − | Weekly; the mean of the weeks in the window |
| Continuing claims | − | Weekly; the mean of the weeks in the window |
| CB consumer confidence | + | |
| JOLTS job openings | + | |
| Chicago PMI | + | |
| ISM manufacturing employment | + | Where a consensus exists |

**Score:** Z = the mean of the available signed ingredient surprises. **Equal weights and fixed signs; no fitting** (72 events are too few to fit weights).

## Tests (discovery)

- **T1:** Spearman(Z, S) > 0, one-sided p < .05.
- **T2, the trade:**
  - **Entry:** when \|Z\| ≥ 0.5, enter USD/JPY at the 08:25 New York minute open in Z's direction (Z > 0 → long USD), at ask for longs, bid for shorts.
  - **Stop:** D = the median \|USD/JPY mid move 08:29 → 09:30\| over the prior 12 NFP releases (causal).
  - **Exit:** at 09:30 New York.
  - **Fills:** stop-first. **Worst-fill rule:** if the stop is crossed inside a minute, the fill is that minute's extreme beyond the stop (the 08:30 release minute can gap).
  - **Costs:** the real spread + 0.70 bp commission.
  - **Pass:** mean R > 0, one-sided p < .10, **and** above the 95th percentile of random directions on the same days (1,000 seeds).

**Reported:**
- each ingredient's own Spearman with S;
- the sanity slope (USD/JPY 08:29 → 09:30 move vs S, expected positive);
- EUR/USD mirrored (Z > 0 → short EUR);
- the stop-fill (not worst-fill) result as a bracket;
- win rate, average win/loss, $ at $15 risk.

## Pass

T1 and T2 → the V1 2021-2023 one-shot check: Spearman > 0 (p < .10) and T2 mean R > 0.

## No rescue

Ingredient list, signs, windows, threshold, stop and exit are frozen. Any other weighting or ingredient set is a new pre-registration.
