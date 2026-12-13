# PRE-REGISTRATION FXE-2: US Treasury auction demand -> USDJPY (and EURUSD) after 13:00 ET (2026-11-09)

Written before any FX outcome is joined. Novel for FX (inventory §5 item 3). On MNQ (v23.22) auction strength was priced within the first minute and the afternoon was null; FX is tested on its own (§2: one market's result is not evidence for another).

## Counterparty block (§23 rule 3)
| Question | Answer written before the test |
|---|---|
| Statistical | Does an auction's demand strength (bid-to-cover and indirect-bidder share vs that tenor's recent auctions) predict the USDJPY move after the 13:00 ET result, beyond the first minute? |
| Economic | Weak demand means yields must rise to clear supply, which raises the US-Japan rate gap and supports USD vs JPY. Strong demand does the opposite |
| Counterparty | **Primary dealers**, who must bid at every auction and absorb what end investors do not take. After a weak auction (a "tail") they hold unwanted duration and must sell or hedge it over the following hours. Constraint: balance-sheet and risk limits, not a rate view |
| What makes them wrong / vulnerable | A weak result (low bid-to-cover, low indirect share) visible at 13:00 ET; their hedging should keep pushing yields (and USDJPY) in the same direction for a while |
| Execution | Decision at the close of the 13:01 bar (13:02:00 ET), market order at the bid/ask, exit by 16:50 ET (same day) or 12:59 next business day; delay curve 13:05 and 13:15 descriptive |
| Testable prediction a noise pattern would not make | The follow-through has the **same sign as the first-minute reaction** (positive control), scales with the size of the demand surprise, and is absent at 13:00 on non-auction days (placebo) |

## Definitions (fixed now)
- Auctions: `../MNQ-Futures-trading/data/treasury_auctions/coupon_auctions_2011_2025.csv`, 13:00 ET close, tenors 5/7/10/20/30 years, as in MNQ v23.22. Per tenor: causal z of bid-to-cover (s) and indirect share (s2) vs the previous 8 auctions; the day score **S = mean of (s + s2)/2 across that day's auctions**. S > 0 = strong demand = predicted USD weaker.
- Prediction sign for USDJPY: direction = -sign(S) (strong demand -> short USDJPY). For EURUSD: +sign(S).
- **T0 (positive control, descriptive):** Spearman(S, USDJPY 12:59 -> 13:01 close move); expected negative.
- **T1 (primary):** USDJPY trade in direction -sign(S), entry at the 13:01 bar close, exit at the 16:49 bar close, net of the measured spread with a minimum 1.2-pip round trip.
- **T2:** the same trade held to the 12:59 bar close of the next business day (one night's swap charged; no weekend: Friday auctions exit at 16:49).
- **T3 (held-out pair):** T1 on EURUSD, direction +sign(S), minimum 1.0-pip round trip.
- **Discovery 2020-01 to 2023-12 only.** V1 2024-25, V2 2015-19, V3 2026 not computed.

## Pass bar
Per test (T1, T2, T3): mean net > 0 with one-sided p < .05 after Holm over the three; AND positive in both halves (2020-21, 2022-23); AND above the 95th percentile of 1,000 placebos (the same rule on random non-auction business days at the same clock times, with random signs). Falsification: the dose-response by |S| tercile must not be reversed (top tercile ≥ bottom tercile).

## If a test passes
Freeze, one shot on V2 (2015-19), then V1; then the second-source check (§23 rule 2). Power note: about 330 auction days in discovery; a 1-pip effect on a 15-pip standard deviation is not detectable; only several pips is.

## No rescue
No other score, window, tenor subset or pair is tried if this fails.
