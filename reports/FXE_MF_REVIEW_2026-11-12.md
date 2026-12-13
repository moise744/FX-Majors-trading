# FX medium-frequency hunt: review (FXE-11, §30 questions), 2026-11-12

## Results
| ID | Study | Result |
|---|---|---|
| FXE-9 | Laggard catch-up in the dollar factor (15 min) | NULL: EURUSD −0.77, USDJPY −1.01 pips net; gross ≈ 0 or negative; below placebo |
| FXE-10 | MNQ 1-minute shock → FX 15-30 min | NULL: −0.73 to −1.08 pips, 0/4; EURUSD co-moves in the same minute, USDJPY does not react |
Together with the earlier closed work (FX_H49 streak reversal real but below cost, FXF-8 release ticks not capturable at 0.5 s, FXF-15 fix flows, FXF-16 session opens, FXF-17 home hours, FXE-2 auctions priced in about 1 minute).

## The §30 questions, briefly
1. Information not measured: order flow and depth across pairs (not owned), retail positioning (not free historically), option-expiry strikes (not free).
2. Participant behaviour not observed: dealer inventory and quote updating at sub-second speed.
3. Historically unavailable: multi-pair tick data outside release hours (Dukascopy throttling; FXCM is 1-minute only).
5. Horizon ignored: none at medium frequency; multi-week effects (carry) are outside the objective.
8. Execution information missing: real broker fills from Kigali; the demo/paper record will measure it.
10. Framework assumption that could suppress discovery: the minimum round-trip cost (1.0 / 1.2 pips) is above raw ECN spreads (0.1-0.3 pip). Even at zero cost, FXE-9 and FXE-10 are gross-negative, so the cost assumption is not what hides an edge here.
Manufacturing check: clean (two pre-registered tests, no rescue, placebo and controls reported).

## Conclusion
At 1-minute resolution and retail speed, EURUSD and USDJPY medium-frequency direction is priced: cross-pair and cross-market information arrives within the same minute or not at all. Conclusion C/A for this layer; no candidate.
