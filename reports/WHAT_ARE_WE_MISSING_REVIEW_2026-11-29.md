# "What are we missing?" review, 2026-11-29 (FX + MNQ + other markets)

**Scope since the last review (6.101 FX; MNQ v23.161):** about 45 pre-registered studies across FX, gold/silver, oil, crypto, S&P options and MNQ. They cover:
- levels;
- patterns, multi-timeframe;
- dollar carry, momentum, reversal;
- trends;
- dip-buying;
- option selling;
- the Fed calendar;
- prop-firm economics.

**Confirmed out of sample: none.** The only standing candidate is still ODM1-T (MNQ), whose last independent test is the S1 forward record.

## Answers to the ten questions

1. **Information MNQ/FX respond to that we have not measured:** real-time news and order flow at sub-second resolution; options flow and dealer positioning intraday; consensus surprises with exact timestamps. **None is owned or free.**
2. **Participant behaviour not observed:** who trades at the open (auction imbalance), stop clusters, retail positioning (OANDA/IG data needs accounts).
3. **Historically unavailable:** MBO 2021-25 (and the owned MBO was deleted 2026-11-15); 2026+ FX prices are sealed by our own rule.
4. **Not point-in-time reconstructed:** consensus forecasts and news sentiment before 2021 (GDELT 2021-23 is finishing for FXI-37).
5. **Horizons ignored:** few; minutes to months are now covered. Pure long-term investing is documented separately (index funds).
6. **Interactions not investigated:** state × event × reaction across layers is mostly exhausted on owned data; the remaining ones need the missing layers above.
7. **States not conditioned on:** none important with owned data (20+ ODM1-T state screens, Holm-null).
8. **Execution information missing:** real broker fills, spreads and slippage, which only a demo/paper account gives.
9. **Earlier validated edges that relied on unavailable information:** the archived MBO / insider-flow / options edges.
10. **Assumption that could suppress discovery:** the no-purchase rule (cheap data such as NQ futures 2012-19 or OPRA options would open real tests); also the strict BH gates on correlated cells. The latter is deliberate: loosening it would manufacture edges.

## Manufacturing check

Clean. Near-misses were not rescued:
- gold TSMOM p .018 vs .0167;
- crypto trend (followed by a separate, pre-written confirmation, which failed);
- Nasdaq dip-buy p .051.

The gold/silver variant was withdrawn as a duplicate.

## Conclusion and priorities

Free-data discovery is at strongly diminishing returns. The highest information value now:

1. **The S1 forward/paper record of ODM1-T.** It needs a demo or IBKR paper account; the bot and the routine are built.
2. FXI-37 when GDELT 2021-23 completes.
3. Real option prices from the daily chain collector (weeks to months).
4. **Owner decisions that would unlock real tests:**
   - small data purchases (e.g. Databento NQ 2012-19 bars under $1; OPRA options);
   - a free OANDA/IG demo for retail-positioning data.

The hunt continues on owned data at a slower cadence, with a higher novelty bar.
