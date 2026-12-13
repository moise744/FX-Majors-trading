# Review 3: "What are we missing?" (RESEARCH_RULES.md v6 §22), 2026-11-21, after 11 studies since Review 2

## Where we stand

| Study | Question | Result |
|---|---|---|
| FXI-8 | Fed Chair speeches/testimony | USD activity +76% (PASS); tone → direction ρ +0.30, n 24 (hint) |
| FXI-9 | The next day after a Fed speech | NULL: the effect is over within the hour |
| FXI-10 | ECB Board speeches → euro (daily) | Activity +6% PASS; tone → direction ρ +0.11 PASS (same-day association, no times), FXCM-reproduced |
| FXI-11 | Six other central banks (BIS texts) | Family not supported (0/6); BoE tone ρ +0.26 and RBA activity +9% are leads |
| FXI-12 / V1 | Dairy auction → NZD | Discovery PASS (direction and activity), **V1 FAIL**: a real edge in 2015-2016 that was priced out by 2018 |
| FXI-13 | Fed speeches → gold | Activity +18% (Chair +63%) PASS; tone → gold ρ −0.12 (hint, 5/5 years) |
| FXI-14 | US data surprises → gold after 5 minutes | NULL: a huge reaction in the first 5 minutes (ρ −0.47), nothing after |
| FXD-1 | Speed-of-pricing map | Data: about 2/3 priced within 5 minutes. **FOMC: only about 1/3 within 5 minutes** |
| FXI-15 / V1 | FOMC first-move continuation | Discovery PASS (USD and gold, FXCM), **V1 FAIL with the sign reversed**: continuation 2015-2019, reversal 2020-2023 |

**Conclusions (§1.3):**
- **Timing/magnitude:** several solid effects. Fed (and especially Chair) and ECB policy talk, FOMC, US data. Fed speeches are confirmed on V1/V2/FXCM. Use: risk management.
- **Direction:** still **A at retail speed**. Every direction effect that passed discovery either died (dairy) or flipped (FOMC) on held-out years. The open hints (ECB, BoE, Fed Chair and Fed → gold tone) all need timed forward data.

## The ten questions

1. **Information not yet measured:**
   - intraday rate expectations (Fed funds futures/OIS, Treasury yields at minute resolution): not owned, and the most important gap;
   - FX options (risk reversals, implied volatility): not owned;
   - prediction markets (Kalshi Fed/CPI markets, captured forward only).
2. **Participant behaviour not observed:** real flows (CLS, bank flow), dealer positioning, corporate hedging. DATA-LIMITED.
3. **Historically unavailable:** speech **times** outside the Fed (ECB/BIS give dates only); GDT publication time (inferred from FXD-1 to be minutes after the close).
4. **Exists but not reconstructed point-in-time:** Kalshi history before our capture; Fed calendar *before* the event (captured only from 2026-11-20).
5. **Horizons ignored:** multi-day effects of the *level* of policy communication (e.g. a week of hawkish talk → a trend); slow, carry-like premia (the archived carry result: about 2%/yr G10, never re-tested in v6).
6. **Interactions not investigated:**
   - speech tone × the market's first reaction (does a hawkish speech that the market *ignores* in minute 1-5 behave differently?);
   - volatility regime × event.
7. **States not conditioned on:** the policy cycle (hiking / holding / cutting). **FXI-15's reversal coincided with the 2022 hiking cycle**, a candidate state, but it would be a new pre-registered definition, not a rescue.
8. **Execution information missing:** sub-minute quotes (to know what is capturable in seconds); real broker spreads during events.
9. **Earlier validated edges' information:** order flow, options, insider flow; none owned for FX.
10. **Could the framework be suppressing or manufacturing discoveries?**
    - **Manufacturing risk found:** the discovery pass rule (Holm + at least 4 of 6 years positive) **lets decaying effects pass**. Both dairy (2015-2017 strong, 2018-2020 negative) and FOMC (2020 negative) passed with their last discovery years already wrong-signed, and then failed V1. **Proposed rule change (from now on, written before any new test):** a discovery pass also needs the **last two discovery years to be non-negative in sum**; otherwise it is labelled **DECAY-FLAGGED**, not sent to V1, and kept for the forward record. This would have saved both V1 sets without blocking any effect that later held (Fed speech volatility had positive recent years).
    - **Suppression risk:** low power for direction tests (small n per event type) means real but small effects fail. The answer is more cases (forward) or pooling **pre-registered** families, not looser bars.

**Manufacturing check:**
- Two V1 sets were spent on decaying effects; both failed honestly; nothing was promoted.
- The only SUPPORTED effect (Fed speech volatility) rests on discovery, V1, V2 and FXCM.

## Ranked next steps (information value per cost)

1. **Adopt the decay gate** (above) as a framework rule, RESEARCH_RULES.md §18.2, before the next test.
2. **Build the daily risk calendar** from the live collector: each morning, the day's Fed/ECB policy speeches (with times and speaker rank), FOMC/ECB/other decisions and high-importance US releases, each with its measured activity multiple from the Truth Sheet. This turns the confirmed findings into a daily tool for the owner, and also creates the timed forward record that the open direction hints need.
3. **Carry, re-checked under v6 rules** (the archived G10 carry premium is the only slow, cost-surviving effect ever found here). Owned data, V1/V2 untouched for this family, horizon = days to weeks.
4. **Speech tone × first reaction interaction** for the Fed (discovery 2015-2020): pre-registered, power counted first.
5. **Policy-cycle state** (hiking/holding/cutting, defined from the owned rate history) as a conditioning variable for event reactions: a new family with its own discovery, never a rescue of FXI-15.
