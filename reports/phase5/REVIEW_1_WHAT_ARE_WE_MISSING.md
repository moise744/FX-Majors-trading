# Review 1: "What are we missing?" (RESEARCH_RULES.md v6 §22), 2026-11-18, after 8 studies

## Where we stand

| Study | Question | Result |
|---|---|---|
| FXI-1 / FXI-2 | Scheduled US data surprises in or before big swings? | NULL (15.5% vs 13.7%; 59% of swings have no scheduled trigger) |
| FXI-2 T3 | Central-bank decisions in big swings? | PASS, but small: 5.7% vs 0.9% (a positive control for the method) |
| FXI-5 | Home-economy releases (UK CPI; Canadian LFS and CPI)? | NULL / MARGINAL (USDCAD 7.7% vs 1.3%, Holm .14) |
| HV-CPI-v1 | Our CPI view beats the consensus? | Headline 83% of 12, not significant after Holm |
| HV-FAMILY-v2 | Same idea on core PCE, GDP, payrolls (ADP) | NULL; the consensus is as accurate or better. HV-CPI-v1 is most likely chance |
| FXL-1 | What do the swings look like? | Most are slow grinds (median about 10 h, 85% not jump-like), the same with or without scheduled news |
| FXI-4 | Unwinds of crowded weekly speculative positions? | NULL (22.5% vs 20.9%; 50% against the crowd) |
| FXI-3 | Unscheduled news (GDELT) | Pending: data 89% downloaded; rules frozen |

**Conclusion so far (reported separately, §1.3):** **A** for scheduled public information and weekly positioning. Big swings in the majors are not explained by information that is public, scheduled and free, beyond a small decision effect. No candidate.

## The ten questions

1. **Information MNQ/FX respond to that we have not measured:** unscheduled news (FXI-3 next); central-bank speeches between meetings (texts held for 2015-19, untested); other countries' consensus (owner decision on Forex Factory); Chinese data (not collected).
2. **Participant behaviour not observed:** real flows (bank flow, CLS volumes), options hedging and option expiries (risk reversals, strikes), corporate and real-money rebalancing beyond month-end. All paid: **DATA-LIMITED**.
3. **Historically unavailable:** intraday yields (rate expectations minute by minute), order books, non-US consensus before 2015.
4. **Exists but not reconstructed point-in-time:** euro-area and Japanese first prints (no free vintages), ECB texts after 2017, BoE 2015-16, RBA/RBNZ holds.
5. **Horizons ignored:** multi-day trends (S3) cannot be compared with controls. Sub-hour moves were dropped with S1 (fat tails); a percentile-based jump definition could revive them (needs the owner's agreement, §v2 rule).
6. **Interactions not investigated:** news × positioning; decisions × surprise size; regime (risk-off vs calm) × any of these.
7. **States not conditioned on:** volatility regime (controls are matched on it, so it is untested as a driver), risk-off days (VIX), US-Japan rate differential level.
8. **Execution information missing:** irrelevant until a cause is found.
9. **Earlier validated edges and their information:** the archived edges all used order flow, options or insider flows, none of which are owned now.
10. **Could the framework be suppressing a discovery?** Possibly in two places:
    - matched controls exist mainly in calm regimes, so swings in turbulent periods (2020) are under-tested;
    - "big swing" is defined in volatility units, so the absolute biggest moves (in pips) in calm years are compared like any other.
    Neither change is made here: they would be new pre-registered definitions.

**Manufacturing check:** nothing is being promoted. The only nominal hit (HV-CPI-v1) was correctly not adopted and failed replication. **Multiplicity:** 8 study families so far; each used Holm internally; no pass besides the expected decision effect.

## Ranked next steps (information value per cost)

1. **FXI-3 unscheduled news** (data nearly complete; rules frozen). The highest value.
2. **Owner decision: Forex Factory terms** → other-country consensus, so FXI-1 can be repeated for EUR, JPY, GBP, CAD, AUD, NZD and CHF releases.
3. **Central-bank communication between meetings** (Fed and BoJ speeches, programme I): texts are partly held; needs blind classification rules.
4. **Regime-conditioned repeat** of the scheduled-surprise test on risk-off days (a VIX state), pre-registered as a new study, **only** if FXI-3 is also NULL.
5. The forward record keeps accumulating (collector): the cleanest future test set.
