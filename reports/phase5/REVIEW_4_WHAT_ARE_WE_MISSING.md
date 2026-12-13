# Review 4: "What are we missing?" (RESEARCH_RULES.md v6 §22), 2026-11-21, after 11 studies since Review 3

## Where we stand

| Study | Result |
|---|---|
| FXENG-2 carry | About +1%/yr before swap markups, about 0 after a 1% markup: not a retail income |
| FXI-16 policy cycle (+ trend filter) | NULL; the filter's gain came from trading less (the opposite filter did the same) |
| FXI-17 quiet vs event-day technicals | NULL; breakouts worse on news days (whipsaw) |
| FXI-18/19 month-end fix | Discovery fail; post-hoc fix-day USD weakness (6/6 years) failed V1 |
| FXI-20 gotobi | Discovery PASS; V1 same sign (3/3 years) but half the size, FAIL → forward test F1 |
| FXI-21 home hours | Family NULL (0/8); EUR and NZD consistent → forward test F2 |
| FXI-22 gold fix | NULL |
| FXI-23 weekend gaps | NULL (gaps fill less often than ordinary gaps) |
| FXI-24 hour-of-day scan | NULL after costs; real but tiny drifts (AUD/NZD 05 UTC +1 bp/h, 6/6 years) are below the spread |

**Conclusion (§1.3):** **A for direction at retail speed and retail cost.** The magnitude/state map is solid.

## The main insight of this round: the binding constraint is COST, not the absence of effects

Several effects are **real and persistent** (the same sign every year), but **smaller than the round-trip spread**:
- gotobi about +1.3-1.7 pips per day;
- AUD/NZD +1 bp in the 05 UTC hour vs a 1.3-1.6 bp spread;
- the EUR noon dip about −0.8 bp;
- the euro home-hours weakness about −1.6 bp/day.

The market is not "random"; it is **efficient up to the cost of trading**. Free public information is priced within minutes, and tiny recurring flows survive only because they are too small to arbitrage at retail cost.

## The ten questions (short)

1. **Unmeasured information:** FX options (implied volatility, risk reversals); intraday rates; order flow. Free daily implied-volatility indices exist: **Cboe EVZ (euro), GVZ (gold, owned in the MNQ repository)**.
2. **Participant behaviour:** real flows (not owned). Weekly MoF/SNB flows were tested earlier (NULL).
3. **Historically unavailable:** ECB/BIS speech times (forward only).
4. **Not reconstructed PIT:** none new.
5. **Horizons ignored:** multi-day *volatility* regimes (implied vs realised).
6. **Interactions:** event effects × the implied-volatility regime (are Fed-speech hours worse when implied volatility is high?), which would sharpen the risk tool.
7. **States:** the implied-volatility state for gold (GVZ spikes: fear → reversal?).
8. **Execution:** the effects below cost would need **sub-retail costs** (institutional ECN plus commission); the owner's real broker spreads are unknown. A spreads table from the owner's broker would let the gotobi / 05 UTC effects be re-costed honestly (engineering, not discovery).
9. **Earlier validated edges:** none in free data.
10. **Suppression/manufacturing:** our cost model uses Dukascopy ECN spreads, already tight, so we are not suppressing by over-charging. The decay gate and the post-hoc → V1 route correctly stopped two illusions (the month-end fix, the FOMC first move).

## Ranked next steps

1. **The owner's real trading costs:** a screenshot or table of the owner's broker spreads and commissions for EURUSD, USDJPY, AUDUSD, NZDUSD and gold, to re-cost the near-miss effects (owner action).
2. **The implied-volatility state (Cboe EVZ, GVZ)** as a condition for the confirmed event-risk effects (Fed/ECB/FOMC), plus GVZ spikes → gold's next days (direction). A new information layer, free and daily.
3. **Forward checkpoints F1/F2** (December 2027); F3/F4 when the counts allow.
4. **Keep the collector and the daily calendar healthy.**
