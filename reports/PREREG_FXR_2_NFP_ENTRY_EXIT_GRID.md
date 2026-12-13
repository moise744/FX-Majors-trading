# PRE-REGISTRATION FXR-2: NFP ingredient signal, entry-time × exit-time grid

Written 2026-11-29, after FXR-1 (row 6.168) and BEFORE any FXR-2 number. Owner request: do not enter only 5 minutes before the release (already priced in); try many entry times up to about 10 hours before and longer holds, and let the data choose.

## Disclosure
FXR-1 already showed on 2015-2020 that the ingredient score Z does not predict the NFP surprise (rho −0.19) and that the 08:25 → 09:30 trade loses. This grid reuses the same events and the same Z, so it is a **second look at the same discovery data**; any survivor needs the one-shot V1 check (2021-2023) and the bar is a BH-corrected grid, not a single test.

## Counterparty block (§37)
- Statistical: does a position in Z's direction, opened hours before NFP, earn money by some exit after it?
- Economic: if Z carries information, the market may price it gradually before the release (pre-release drift) rather than in the surprise.
- Counterparty: traders who position only on the consensus and react at 08:30; late entrants who buy the move after it has drifted.
- Wrong side / vulnerability: if early drift exists, those entering in the last minutes buy an already-priced move.
- Testable prediction that noise would not give: the profit should sit in the **pre-release segment** (entry → 08:29) and grow with |Z|.
- Execution: market orders at bid/ask; stop on minute bars; the release-minute worst-fill rule.

## Design (fixed)
- Events, Z (7 ingredients, equal weight, causal standardisation), |Z| ≥ 0.5 trigger, direction rule, costs (spread + 0.70 bp): identical to FXR-1. **Ingredient cut-off = the entry time** (nothing released after entry is used).
- Entry times before 08:30 NY: **10 h, 6 h, 3 h, 1 h, 30 min, 5 min** (entry at that minute's open).
- Exits: **09:30 NY** (release + 60 min), **12:00 NY**, **16:00 NY**.
- Stop D = median |close move from entry time to exit time| over the prior 12 NFP releases (same window); fixed stop, no trail; worst fill inside a bar that crosses the stop.
- Pairs: USDJPY (long USD = long), EURUSD (long USD = short). 6 × 3 × 2 = **36 cells**.
- Discovery 2015-2020 only. 2021+ prices are not loaded.

## Pass (discovery)
A cell survives if: mean R > 0; BH q < .10 over the 36 one-sided t-test p-values; mean R above the random-direction 95th percentile (1,000 draws); above the always-long-USD mean in the same cell; and both neighbouring entry times (same exit, same pair) have mean R > 0.
Survivors → one-shot V1 2021-2023 with the frozen cell (pass: mean R > 0, one-sided p < .05).

## Reported, not gated
For every cell: pre-release segment (entry → 08:29 close) and post-release segment (08:29 → exit) in R, unstopped, in Z's direction; win rate; average win/loss; $ at $15 risk; by year. Also the same grid with every release (sign of Z, no threshold) as a descriptive line.

## AMENDMENT 1 (2026-11-29, before any result was read)
The first run was interrupted by the owner mid-way; its output was not read or reported. Owner instruction: entries only BEFORE the release, as early as the Asian session, then wait for the news; never enter after the announcement, and stay close to it.
- Entry times: **13 h (≈19:30 NY the evening before, Tokyo open), 10 h, 6 h, 3 h, 1 h, 30 min, 5 min** before 08:30 NY.
- Exits: **08:29 NY** (exit just before the release: pure pre-release drift), **09:00 NY**, **09:30 NY** (replace 12:00 and 16:00).
- Grid 7 × 3 × 2 = **42 cells**; every other rule unchanged (BH q < .10 over 42, neighbours, random-direction 95th, always-long-USD).
