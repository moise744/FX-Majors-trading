# PRE-REGISTRATION FXI-7: Fed speeches between meetings and the dollar, 2015-2020 (2026-11-19)

Written **before** any speech text has been downloaded, and before any speech time has been joined to a price. What is known so far: the Federal Reserve's public speech index (`https://www.federalreserve.gov/json/ne-speeches.json`, retrieved 2026-11-19) lists 327 speeches by the Chair, Vice Chairs and Governors in 2015-2020, each with a time of day in Eastern time. Five times were spot-checked against well-known speeches and match (Jackson Hole 2016 and 2018 at 10:00, 2018-11-28 at 12:00, 2019-06-04 at 09:55, 2020-08-27 at 09:10). Only counts by year, hour and speaker title were looked at. Programme I (RESEARCH_RULES.md §14). Discovery 2015-2020 only.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Statistical | Does USD volatility rise after a policy-relevant Fed speech, beyond matched times? Does the speech's hawkish-minus-dovish language predict the USD direction over the next hour? |
| Economic | Speeches between meetings are how the Fed moves rate expectations without a decision; markets re-price the path of rates |
| Counterparty | Holders of rate and USD positions built on the previous guidance; option sellers pricing a quiet hour |
| What makes them wrong | A shift in tone from a senior official that changes expected policy |
| Execution | Not tested here. The text is public at the release time; the market reads it within minutes. A "within the hour" finding may still be too fast to trade by hand |
| Prediction a noise pattern would not make | (a) Excess volatility, larger for the Chair than for Governors (speaker importance). (b) A deviation of tone from the speaker's own recent tone that points the USD's way. (c) Neither effect for speeches with little policy content |

## Data (frozen)

- **Speeches:** the index above; keep Chair, Vice Chair, Vice Chair for Supervision and Governor speeches dated 2015-01-01 to 2020-12-31. Each text is downloaded once from the listed page into the raw store (SRC-10 family; generic client name; polite pacing of at least 2 seconds), with its hash. The text = the page's main article body, HTML tags removed.
- **Release time t:** the index time, interpreted as America/New_York (`publication_time_quality = "scheduled"`). Disclosed limit: this is the scheduled delivery/release time; the actual text may appear a few minutes later.
- **Prices:** Dukascopy mid (`detector.prepare`), the 7 USD majors, 2015-2020 only (asserted).
- **USD return over a window:** the mean over the 7 pairs of the log mid change signed so that positive = USD stronger (EURUSD, GBPUSD, AUDUSD and NZDUSD sign-flipped).
- **Volatility measure Y:** for each pair, log(range over (t, t + 60 min] / the causal median of the same quantity at the same New York 15-minute slot over the previous 60 usable FX days, `burstvol.causal_slot_median`); Y = the mean over the pairs with at least 50 valid minutes in the window. V = the same over [t − 60 min, t).

## Text scoring (frozen now; a dictionary method, no AI reading of the texts)

Lower-case the text; tokens = runs of letters.
- **Policy content:** P = the number of occurrences of these terms: "inflation", "interest rate", "interest rates", "monetary policy", "federal funds", "policy rate", "balance sheet", "rate increase", "rate increases", "rate cut", "rate cuts". **Policy-relevant speech: P ≥ 10.**
- **Hawkish and dovish counts** (Apel and Blix Grimaldi 2012 style: a modifier within the 3 tokens before a target word):
  - targets: inflation, inflationary, prices, wages, growth, economy, employment, demand, activity, rates;
  - hawkish modifiers: increase, increased, increasing, increases, high, higher, rising, rise, strong, stronger, robust, upward, elevated, accelerating, tight, tighter, solid, firm, firming;
  - dovish modifiers: decrease, decreased, decreasing, low, lower, falling, fall, weak, weaker, weakening, downward, subdued, soft, softer, slow, slower, slowing, sluggish, muted, modest.
  - plus stance phrases, each counted once per occurrence: hawkish "remove accommodation", "removing accommodation", "further gradual increases", "gradual increases", "tighten", "tightening", "normalization", "normalize"; dovish "accommodative", "patient", "patience", "lower the federal funds rate", "easing", "ease", "downside risks", "act as appropriate", "support the economy".
- **Score:** S = (hawkish − dovish) / (hawkish + dovish), 0 if both are 0.
- **Tone change:** ΔS = S minus the mean S of the previous 10 policy-relevant speeches by any Fed official (causal; the first 10 are warm-up).

## Exclusions (frozen)

A speech is excluded if:
- any scheduled US item (`first_print` or `decision` in the item store, region US) has a first_known within [t − 120 min, t + 60 min];
- or the FX market is closed (fewer than 5 pairs with ≥ 50 valid minutes in (t, t + 60 min]).

## Controls

For each speech, up to 6 control times, drawn with seed 20261119:
- same weekday and the same minute of the day;
- dates within ±8 weeks;
- no Fed speech within ±2 h;
- no scheduled US item within the same exclusion window;
- the market open by the same rule.

Y_c and V_c are the means over the controls.

## Tests (one-sided; Holm across T1-T4)

- **T1 (volatility, policy-relevant speeches):** OLS of (Y − Y_c) on (V − V_c) with a constant, robust standard errors; the constant > 0.
- **T2 (speaker importance):** the same constant for Chair speeches minus that for Governor and Vice Chair speeches > 0 (Welch on the residuals).
- **T3 (direction):** Spearman(ΔS, USD return over (t, t + 60 min]) > 0 over policy-relevant speeches after warm-up.
- **T4 (direction, clear cases):** among speeches with |ΔS| above its median, the share where sign(ΔS) = sign(USD return) > 50% (binomial).
- **Falsification F1:** T1 and T3 on low-content speeches (P < 10) should show no effect: if their constant or Spearman is at least as large as the policy-relevant one, the result is labelled "not policy-specific".

**Pass:** Holm p < .05, and the same sign in at least 4 of 6 years. A direction pass (T3 or T4) also needs F1 not triggered.

**Power (stated now, before any data):** with about 150-200 policy-relevant speeches, a Spearman of 0.2 has power of about 0.75-0.85 at α 0.05 one-sided. Smaller effects will not be detected. Under-powered, not "absent", is the reading for a near miss.

## Interpretation (stated now)

- **T1 passes, T3/T4 fail:** Fed speeches move the dollar, but the dictionary cannot tell which way. That is a magnitude/state fact (like the decision effect), not a direction signal.
- **T3 or T4 passes:** speech tone carries direction. That needs a V1 (2021-2023) test with the dictionary frozen, and a check that the effect does not happen only in the first minute (execution).
- **All fail:** at this resolution, Fed speeches add nothing measurable to the dollar beyond time of day and recent volatility.

## No rescue

The word lists, P threshold, windows, warm-up, exclusions, controls and tests are fixed. Any change is a new study ID (e.g. a different lexicon is FXI-7b and counts in the family).
