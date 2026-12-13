# PRE-REGISTRATION FXI-14: "trade the news" for gold — US data surprises → gold direction after a realistic delay (2015-2020 discovery) (2026-11-21)

Written before any gold price has been joined to a release. Counts only: 952 US release times 2015-2020 carry at least one core series with a consensus (the FXI-1 `surprises()` construction, validated and cleaned in 6.32), 241 of them with |net surprise| ≥ 1. Gold data validated in 6.53. New family (gold). V1/V2 for gold untouched.

## The claim being tested

A common educator claim: "when US data beats expectations, the dollar rises and gold falls; trade it." The test separates:
- the **immediate** reaction (first 5 minutes; a retail trader is usually too late);
- the **tradable** part (from minute 5 to minute 65).

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Statistical | After the first 5 minutes, does gold keep moving opposite to the USD-signed surprise? |
| Economic | Stronger data or higher inflation means higher expected US rates and a stronger dollar, so gold falls |
| Counterparty | Gold positions not yet adjusted; slow-reacting participants |
| What makes them wrong | A surprise not yet fully priced |
| Execution | Entry at t + 5 min at the ask/bid (real spread), exit at t + 65 |
| Prediction a noise pattern would not make | The immediate reaction is strongly negative (a positive control); a continuation shows the same sign after minute 5 |

## Data and definitions (frozen)

- **Surprises:** `engine.info.surprise.surprises()` on the cleaned item store.
  - usd_z = z (actual − consensus over the causal sd of the last 24 errors) × the series' USD sign.
  - **Net surprise S** at a release time t = the mean usd_z of all core series released at t.
- **Gold:** Dukascopy XAU/USD mid (`engine.gold_corpus`, `detector.prepare`), 2015-2020 (asserted).
  - g₀ = log mid change t → t + 5 min;
  - g₁ = t + 5 → t + 65 min (the last valid mid within 4 minutes is used for each point).
- **Events:** all release times with S defined; the trade uses |S| ≥ 0.5 (an obvious surprise).

## Positive control (must hold, else the study stops as INVALID)

- **C0:** Spearman(S, g₀) < 0 with p < .001.
- If it fails, the timestamps or the data are wrong and nothing else is interpreted.

## Tests (one-sided; Holm across T1-T2)

- **T1 (tradable direction):** Spearman(S, g₁) < 0.
- **T2 (tradable trade):** for |S| ≥ 0.5: sell gold at t + 5 (at the bid) if S > 0, buy (at the ask) if S < 0; exit at t + 65 at the opposite side.
  - Mean net P&L in USD per ounce > 0 (t-test).
  - Also reported per 1 standard lot equivalent (100 oz) and in % of price.

**Pass:** Holm p < .05, the same sign in at least 4 of 6 years (≥ 8 events), and C0 holds.

**Reported:** ρ(g₀, g₁) (continuation vs reversal of the first move), by series group (jobs, inflation, activity), by year.

**Power:** n about 900 for T1; ρ −0.1 → about 0.97.

## Interpretation (stated now)

- **C0 holds, T1/T2 fail:** gold reacts to US data within minutes, and the move is over before a retail trader can act. "Trade the news" for gold is an illusion at retail speed.
- **T1 and T2 pass:** a tradable continuation exists. Next: V1 (2021-2023), then an engineering study.

## No rescue

Series list, signs, z construction, windows, threshold and costs are frozen.
