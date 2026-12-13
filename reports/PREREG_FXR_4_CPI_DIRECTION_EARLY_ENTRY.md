# PRE-REGISTRATION FXR-4: US CPI: is our call on the same side as the surprise? Then enter early

Written 2026-11-29, after FXR-3 (row 6.170) and before any FXR-4 number. Owner: we do not need to match the forecasters' number exactly; what matters is being on the same side (higher or lower than the consensus) as the real result. Entries only before the release.

## Counterparty block (§37)
- Statistical: does sign(our estimate − consensus) match sign(actual − consensus) more than half the time?
- Economic: the consensus is collected days before the release and is rounded to 0.1; the Cleveland nowcast and petrol prices update daily, so late information may not be in the consensus.
- Counterparty: traders positioned on the consensus; they are wrong-footed when the print lands on our side.
- Vulnerability shown at decision time: our estimate differs from the consensus by ≥ 0.05 pt.
- Prediction noise would not give: hit rate rises with |gap|; profit sits on the release segment when the print lands on our side.
- Execution: market orders at bid/ask before 08:30; stops on minute bars, worst fill.

## Events and signals (fixed)
- Release: US CPI m/m headline, 2015-2020 (discovery only; 2021+ prices not loaded). Time = 08:30 NY on the calendar date (BLS schedule).
- Consensus and actual from the validated calendar.
- **G1 = Cleveland nowcast (latest for the reference month, known by the entry time) − consensus.** No fitting.
- **G2 = walk-forward Lasso estimate of the actual − consensus.** FXR-3 inputs; refit before each release on all earlier releases (minimum 24, so it starts in 2017); inputs known by the entry time.
- Signal fires when |G| ≥ 0.05. Direction: G > 0 → CPI higher than expected → long USD.

## T1, "same line" (the main question)
Over firing releases with actual ≠ consensus: hit rate = share with sign(G) = sign(actual − consensus). Pass: hit rate > 50%, one-sided binomial p < .05. Reported for G1 and G2 separately (Holm over 2), with the tie rate (actual = consensus) and the hit rate by |G| tercile.

## T2, early-entry money test (only if the signal passes T1, but run and reported for both)
- Entries 13 h, 10 h, 6 h, 3 h, 1 h, 30 min, 5 min before 08:30 NY; exits 08:29 / 09:00 / 09:30; USDJPY (long USD = long), EURUSD (long USD = short).
- Stop = median |move| over the same window across the prior 12 CPI releases; fixed; worst fill; costs spread + 0.70 bp. All firing releases are traded (ties included: no surprise is the risk we accept).
- 7 × 3 × 2 = 42 cells per signal. A cell survives if: mean R > 0, BH q < .10 over the 42 cells of its signal, above the random-direction 95th (1,000), above always-long-USD, and both neighbouring entries positive. Survivors → one-shot check on 2021-2023.

## Reported, not gated
Pre-release and post-release segments (R, unstopped); win rate; average win/loss; $ at $15 risk; by year; the CPI-surprise → USD move sanity check.
