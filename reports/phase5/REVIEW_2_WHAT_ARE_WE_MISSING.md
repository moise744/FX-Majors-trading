# Review 2: "What are we missing?" (RESEARCH_RULES.md v6 §22), 2026-11-20, after the FXI-7 family closed

## Where we stand (studies since Review 1)

| Study | Question | Result |
|---|---|---|
| FXI-3 | Unscheduled news bursts (GDELT) around big swings | Bursts before and during swings slightly more common (58.6% vs 53.3%); no direction (49%) |
| FXI-6 | The same, forward: does a fresh burst raise the next 2 hours' volatility? | NULL (1/7 pairs; 0/7 without scheduled releases). FXI-3 was a backward-looking selection effect |
| FXI-7 | Fed policy speeches → USD volatility next hour | +15.4%, policy-specific, failed the year rule at n 50 |
| FXI-7b | Replication on 47 different speeches | +22.1%, PASS |
| FXI-7-V1 | One shot on 2021-2023 | +15.2%, PASS |
| FXI-7-FXCM | Second price source | Reproduced in all three samples (+13.2 / +20.8 / +15.1%, per-speech correlation 0.95-1.00) |
| FXI-7-V2 | One shot on 2024-2025 | +8.6%, PASS; 2025 only +3.7% (possible decay); Chair speeches excluded by their own calendar entry |
| FXENG-1 | Can it be traded as a breakout bracket? | No: −1.4 to −2.2 pips per trade, no better than at quiet times. Its use is risk management (stops hit about 30% more often) |

**Conclusions (reported separately, §1.3):**
- **Direction:** **A**. No public, free, point-in-time information tested so far predicts the direction of the majors' big moves. That covers:
  - scheduled US data, including our own house view;
  - home-economy releases (UK, Canada);
  - weekly positioning;
  - unscheduled news volume and tone;
  - Fed speech wording.
- **Magnitude/state:**
  - one SUPPORTED effect: Fed policy speeches raise USD activity for about an hour, in every period and on two price sources;
  - plus the central-bank decision effect;
  - neither is a trade by itself.

## The ten questions

1. **Information not yet measured:**
   - ECB, BoJ, BoE, RBA, RBNZ, SNB and BoC speeches (ECB: 695 texts held, dates only);
   - central-bank press-conference transcripts;
   - Treasury yields intraday (not owned, the most important gap);
   - China data releases;
   - other countries' consensus (Forex Factory not permitted; DATA-LIMITED).
2. **Participant behaviour not observed:** real flows (bank flow, CLS volumes), option hedging (risk reversals, expiries), corporate/real-money hedging. All paid: DATA-LIMITED.
3. **Historically unavailable:** intraday rate expectations, order books, non-US consensus.
4. **Exists but not reconstructed point-in-time:**
   - Fed speeches *before* they happen. The Fed publishes an upcoming-speech calendar, but our history is the after-the-fact index. The forward collector does **not** yet capture that calendar, which the forward test of FXI-7 needs;
   - euro-area/Japanese first-print vintages.
5. **Horizons ignored:** the day after a speech (does the hour's extra activity persist or reverse?); multi-day trends (S3) never tested against information.
6. **Interactions not investigated:**
   - speech × prevailing uncertainty (does the effect depend on how uncertain policy is, e.g. distance to the next meeting, the size of recent surprises?);
   - speech × speaker voting status;
   - news × positioning.
7. **States not conditioned on:** risk-off days (VIX), rate-differential level, the FOMC blackout cycle (speeches cluster just before blackout).
8. **Execution information missing:** sub-minute quotes around speeches. 1-minute bars cannot show whether the first seconds carry a tradable move.
9. **Earlier validated edges' information:** the archived edges used order flow, options and insider flows, none owned for FX.
10. **Could the framework be suppressing a discovery?**
    - **Yes, one found in this round:** the high-importance exclusion contained the Chair's own speeches, so the largest speeches were systematically dropped (Chair n 0-8). The rule is conservative for the effect, but it hides the *most informative* speeches from every direction test. A study designed around Chair speeches (with the exclusion list checked for the events under study, lesson D10) is the natural correction, as a new ID.
    - The year rule (≥ 4 of 6 evaluable years) can block a real effect when a reasonable exclusion leaves few cases (FXI-7). This is not a reason to relax it: FXI-7b showed the right response is a new, independent sample.

**Manufacturing check:**
- Families since Review 1: 8 study IDs.
- One effect promoted (FXI-7). It passed three successive pre-registered, one-shot or disjoint tests (p .0006, .006, .034) and a second source, with a built-in placebo (low-content speeches) that stayed at about 0 each time. Even with a Bonferroni factor for every family run in the v6 programme (about 14), the V1 test alone (.006 × 14 ≈ .09) would be borderline. It is the *consistency across disjoint tests* that carries it, not any single p-value.
- No direction claim was made anywhere.
- One weakening (2025) is reported, not explained away.

## Ranked next steps (information value per cost)

1. **Capture the Fed's upcoming-speech calendar forward (collector source).** This makes the forward test of FXI-7 clean (speeches known *before* they happen, with their scheduled times) and is cheap. **Do first.**
2. **FXI-8: Chair speeches and press conferences only, with direction.** The largest communication events, excluded from all earlier direction tests. Text is available (speeches; FOMC press-conference transcripts are published). Exclusion list checked against the events under study. The direction test uses the same frozen dictionary, plus the volatility test. Power must be counted first (likely about 60-90 events, 2015-2020 discovery).
3. **The day after a policy speech:** does the hour's extra activity carry into the next session (state for the next day)? Cheap, on data already held.
4. **ECB speeches (dates only) → EUR daily range:** a crude but independent replication of "central-bank talk moves its currency"; 695 texts held.
5. **Speech × policy uncertainty interaction** (distance to the next FOMC; recent surprise size), only after 2 and 3.

Deferred: risk-off-conditioned scheduled surprises (low prior after the NULLs); anything needing paid data.
