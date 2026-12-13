# PRE-REGISTRATION FXI-22: the London gold fix — activity, and does the move into the fix reverse after it? (2015-2020 discovery) (2026-11-21)

Written before any gold price has been joined to fix times. Gold data validated (6.53); the England holiday list was validated on 8 known cases (incl. 2020-05-08, 2022-06-03, 2022-09-19, 2023-05-08). Not tested before in this repository (the FX 4 pm fix was: MACRO-20/21, FXI-18/19). Literature clue: price behaviour around the London gold fix (e.g. Caminschi and Heaney 2014; Abrantes-Metz and Metz 2014), mostly before the 2015 move to the electronic ICE/LBMA auction. Staleness flagged. New family. V1/V2 untouched. Decay gate applies.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Statistical | Is gold more active around the 10:30 and 15:00 London fixes? Does the 30-minute move into the fix reverse in the 30 minutes after? |
| Economic | ETF creations and redemptions, central banks, jewellers and bullion banks settle at the fix price. Dealers pre-hedge their fix orders before the auction, so the pre-fix move partly reflects inventory pressure that unwinds after the auction |
| Counterparty | Benchmark-tied participants who must transact at the fix |
| What makes them wrong | Nothing: they pay a liquidity cost for the benchmark |
| Execution | The fade is entered 1 minute after the fix starts and exited 30 minutes later, at the real spread |
| Prediction a noise pattern would not make | The reversal is at the fix times, not at 13:00 London (no fix) |

## Data and definitions (frozen)

- **Gold:** Dukascopy XAU/USD mid (`engine/gold_corpus`, `detector.prepare`), 2015-2020 only (asserted).
- **Days:** London business days (weekday, not an England bank holiday).
- **Fix times (Europe/London):** AM 10:30 and PM 15:00. **Placebo:** 13:00.
- For each time T:
  - pre = log mid(T) − log mid(T − 30 min);
  - post = log mid(T + 31 min) − log mid(T + 1 min);
  - act = |log mid(T + 30) − log mid(T − 30)|, divided by the same quantity at T − 2 h (an activity ratio).

## Tests (one-sided; Holm across T1-T2)

- **T1 (PM fix reversal):** Spearman(pre, post) at 15:00 < 0, **and** less than at the 13:00 placebo. The difference is tested by a day-block bootstrap of ρ_PM − ρ_placebo (2,000 resamples).
- **T2 (AM fix reversal):** the same at 10:30.

**Pass:** Holm p < .05, the predicted sign in at least 4 of 6 years, and the decay gate (2019 + 2020 yearly ρ sum < 0).

**Reported:**
- the activity ratio at the fixes vs the placebo;
- the fade trade: at T + 1 min take the side opposite to pre (buy at the ask if pre < 0, sell at the bid if pre > 0), exit at T + 31 at the opposite side; net in USD/oz and bp, by year;
- the same at the placebo time.

**Power:** about 1,500 days per fix. ρ −0.08 → power about 0.9.

## Interpretation (stated now)

- **Pass:** a daily, benchmark-flow reversal in gold. Next: V1, then an engineering study (spread at the fix, execution).
- **Fail:** the post-2015 auction removed the predictable pre-fix pressure.

## No rescue

Fix times, windows, the placebo and tests are frozen.
