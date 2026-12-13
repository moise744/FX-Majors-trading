# PRE-REGISTRATION FXE-3: Bank of Japan decision digestion in USDJPY (2026-11-09)

Written before any USDJPY outcome on BoJ days is computed. Novel: FOMC (FXF-6) and ECB (FXF-7) digestion were tested and null; the BoJ was never tested (inventory §5 item 2).

## Data (built before this file was finalised; no prices joined)
- `data/events/boj_policy_decisions.csv`: 151 decision dates 2011-2025 from the statement PDF links on boj.or.jp (`/en/mopo/mpmsche_minu/past.htm`, retrieved 2026-11-09 with a generic client name; raw page in `data/events/boj_raw/`, sha256 prefix 495f791ad6cfec64). Suffix b = unscheduled or brought forward (2020-03-16, 2020-05-22). 2020-23: 33 decisions.
- USDJPY Dukascopy 1-minute bid + spread, discovery 2020-01 to 2023-12 only.

## Counterparty block (§23 rule 3)
| Question | Answer written before the test |
|---|---|
| Statistical | Does the USDJPY move on a BoJ decision day (through the governor's press conference) continue over the next 1-3 sessions? |
| Economic | The BoJ communicates cautiously and markets have repeatedly mispriced its direction (YCC changes, 2022-24 exit). A real policy surprise changes the expected JGB-US yield gap, which is absorbed slowly by Japanese institutions that rebalance over days, not minutes |
| Counterparty | **Positioned carry holders and Japanese institutional investors** (life insurers, pension funds) whose hedge ratios and foreign-bond allocations depend on the expected BoJ path. Their constraint: committees and hedging programmes adjust over days |
| What makes them wrong / vulnerable | A decision-day move that shows the market was positioned the wrong way (a large knee-jerk), visible by the end of the press conference |
| Execution | Enter at 16:30 JST (07:30 UTC, after the statement and the 15:30 press-conference start; the statement time is not fixed in advance) in the knee-jerk's direction; exit at 16:30 JST one (H1) or three (H3) business days later, capped at Friday 16:30 New York; swap charged |
| Testable prediction a noise pattern would not make | Continuation should be specific to BoJ days (not the same clock on other days) and larger after larger knee-jerks |

## Definitions
- Knee-jerk K = USDJPY mid-proxy (bid close) change from 08:00 JST to 16:30 JST on the decision day, in pips.
- Trade: direction sign(K), entry at the 16:30 JST bar close (sell at bid / buy at ask), measured spreads with a minimum 1.2-pip round trip; swap (policy differential − 1%/yr) per night, triple into Thursday; standing missing-ask median-spread rule.
- **T1:** H1 trade mean net; **T2:** H3 trade mean net. Holm over {T1, T2}.
- **Pass (each):** Holm p < .05 (one-sided, continuation); AND positive in both halves (2020-21, 2022-23); AND above the 95th percentile of 1,000 placebos (the same rule at the same clock on random non-BoJ business days). Falsification: Spearman(|K|, signed follow-through) ≥ 0 (dose not reversed).
- Disclosed confound: 2022-09-22 was also the day of the Japanese Ministry of Finance's first yen-buying intervention (about 17:00 JST, after entry). It is kept (pre-declared, no removal), and reported separately.
- **Power, disclosed:** n = 33 decisions. Only a very large effect (tens of pips with consistent sign) can pass. A fail is UNDERPOWERED.

## If a test passes
Freeze; one shot on V2 2015-19 (about 46 decisions, including the 2016 negative-rate surprise), then V1; then the second-source check.

## No rescue
No other entry time, horizon, surprise measure (e.g. JGB yields) or pair is tried if this fails.
