# PRE-REGISTRATION FXE-4: multi-lookback breakout confluence ("CTA trigger days") -> EURUSD / USDJPY continuation (2026-11-09)

Written before any outcome is joined. Novel vs the inventory: FX_H12 (prior-week breakout, intraday) and FX_H18 (daily streaks) were single-signal; MACRO-14/15/21 tested monthly momentum factors. Same-day confluence of several trend lookbacks, held 1-3 days, is untested.

## Counterparty block (§23 rule 3)
| Question | Answer written before the test |
|---|---|
| Statistical | When a pair's daily close breaks its 20-, 60- and 120-day closing extremes on the same day for the first time, does it keep moving in the breakout direction over the next 1-3 sessions? |
| Economic | Many trend-following funds (CTAs) use breakouts over standard lookbacks. When several lookbacks flip together, many rule sets add exposure at once, and large funds spread that execution over days |
| Counterparty | **Trend-following funds**, forced by their rules to buy (sell) after the break regardless of price; and the traders who sold the break (faders, option sellers near the range edge), whose stops sit just beyond it |
| What makes them wrong / vulnerable | The faders are wrong once the break holds; the CTAs are price-insensitive, so their remaining flow is predictable from public prices |
| Execution | Decision at the 16:55 New York bar close (before the 17:00 rollover); enter at 17:15 NY at the bid/ask; exit at 16:50 NY one (H1) or three (H3) business days later, capped at Friday 16:30 NY; swap charged |
| Testable prediction a noise pattern would not make | Confluence days continue more than single-lookback (20-day-only) break days (dose-response); a random-day placebo with the same directions does not |

## Definitions
- Daily close = bid close of the 16:55 NY bar; days = NY business days with that bar. Lookbacks need 120 prior closes, so events start in mid-2020 (2019 prices are not loaded: V2 untouched).
- **UP trigger** on day d: close_d > max of the previous 20, 60 and 120 closes (all three), and the close on d-1 was not above all three. **DOWN** mirror. Direction = +1 / −1 on the pair.
- Trade: follow the direction, measured spreads with minimum round trips (EURUSD 1.0, USDJPY 1.2 pips), swap = (dirn x (r_base − r_quote) − 1%) per year per night, triple into Thursday; standing missing-ask median-spread rule. Results in pips and true bp.
- **T1:** H1 mean net (bp, pooled across both pairs); **T2:** H3. Holm over {T1, T2}.
- **Pass (each):** Holm one-sided p < .05; AND positive in both halves (2020-21, 2022-23); AND positive on each pair separately; AND above the 95th percentile of 1,000 placebos (random business days of the same pair, same directions); AND falsification: confluence mean > the mean of 20-day-only break days (break the 20-day but not the 60-day extreme).
- **Power, disclosed:** about 10-20 triggers per pair per year, so about 100-150 events.

## If it passes
Freeze; one shot on V2 2015-19 (decisive for era risk), then V1; second-source check.

## No rescue
No other lookback set, holding period, volatility filter or pair is tried if this fails.

## Addendum before any result (2026-11-09)
Friday triggers are skipped (a 17:15 Friday entry cannot be held without crossing the weekend, which §3 forbids by default). The placebo uses the same rule (Monday-Thursday days only).
