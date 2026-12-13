# FX medium-frequency hunt (RESEARCH_RULES.md v5.0 §23), started 2026-11-12

Owner direction: "go to fx for medium frequency trading". Medium frequency = several trades a day, held minutes to a few hours. Targets: EURUSD and USDJPY (other majors only as signal inputs, never as pooled targets). Data: Dukascopy 1-minute bid + spread 2015-2025 (7 majors); any candidate re-checked on FXCM (§23 rule 2). Sets: discovery 2020-23, V1 2024-25 one shot, V2 2015-19 one shot, V3 2026 sealed. §37 block in every pre-registration.

## Already closed on these pairs (do not repeat)
5-minute streak reversal (FX_H49, real but below cost), VWAP deviation (FX_H48), spread spikes (FX_H50-51), Asian-range and London-range breakouts (FX_H1, FX_H23), London → NY direction (FX_H10), Tokyo drift (FX_H45, cost-rejected), round numbers (FX_H13), fix and option-cut flows (FXF-15), session-open momentum at $10 risk (FXF-16), home-hours weakness (FXF-17), release ticks (FXF-8), Treasury auctions (FXE-2), equity open/close (FXF-18/19).

## Queue
| ID | Study | Why new | Counterparty |
|---|---|---|---|
| ~~FXE-9~~ (done, NULL v5.9: −0.77 / −1.01 pips) | **Laggard catch-up**: when the other majors' USD move over 5 minutes is large but EURUSD (or USDJPY) has barely moved, trade that pair toward the move for the next 15 minutes | The USD is one common factor across 7 pairs; minute-scale catch-up of a lagging pair was never tested (FX_H19 was daily, EURUSD vs GBPUSD only). The signal excludes the target pair's own move (v23.1 lesson) | Liquidity providers who update one pair's quotes more slowly than the dollar moves elsewhere |
| ~~FXE-10~~ (done, NULL v5.10: −0.7 to −1.1 pips) | **Equity shock → USDJPY / EURUSD**: a large 1-minute MNQ move (Databento) with the FX pair still unmoved → follow in the risk direction for 15-30 minutes | FXF-18 tested only the opening move held all day; minute-level equity → FX lead was never tested on these pairs | FX dealers re-pricing risk after equity futures, which move first |
| ~~FXE-11~~ (done v5.11) | Review of the FX medium-frequency hunt (§30 questions), and the summary for the owner | | |
