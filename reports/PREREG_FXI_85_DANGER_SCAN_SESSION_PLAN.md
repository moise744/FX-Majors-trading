# PRE-REGISTRATION FXI-85: the owner's "scan for what can kill the trade" session plan: London-open breakout with a $15-risk stop and trail; does skipping or exiting around danger events help? (discovery 2015-2020) (2026-11-22)

**Owner idea (2026-11-22):**
- before each session, scan for everything that can kill an entry;
- trade only with a stop, risking at most $15;
- aim for big moves;
- keep scanning while in the trade.

Written before any result of this plan has been computed. Earlier related evidence: breakouts are worse on event days (FXI-17); speech brackets whipsaw (FXENG-1); the danger events are measured (the grade-A Fed-speech volatility, FOMC 17-27×, data priced in minutes). V1/V2 untouched for this family; the decay gate applies; the opposite-filter control is built in.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Economic | On clear days, the London open's break of the Asian range reflects European order flow arriving; on event days, scheduled information overrides it and whipsaws the break |
| Counterparty | Asian-range sellers and buyers caught by the European open |
| Prediction a noise pattern would not make | (i) R per trade is worse on danger days than on clear days; (ii) exiting before a coming red/orange event raises R; (iii) both survive a random-skip control with the same skip rate |

## Rules (frozen)

**Markets and data:** XAUUSD, EURUSD, USDJPY. Dukascopy 1-minute bid + spread, `detector.prepare` validity, 2015-2020 (asserted).

**Asian range:** the mid high/low from 00:00 to 07:00 London on the trading day.

**Entry:**
- the first 1-minute close between 08:00 and 11:00 London above the Asian high → long at the next minute's open (ask);
- below the Asian low → short (bid);
- one trade per instrument per day.

**Stop and size:**
- the stop is 0.5 × ADR20 from the entry (ADR20 = the mean FX-day mid high-low over the prior 20 days);
- the position is sized so that the stop = **$15** (results are reported in R and in $ at $15 risk).

**Trail:** a chandelier: stop = max(stop, best 1-minute close − 0.5 × ADR20) for longs (mirror for shorts), on closes.

**Exit:**
- the stop (stop-first within a minute; the fill at the stop, or at the open if it gapped beyond it);
- otherwise at 16:30 London at the opposite side.

**Costs:** the real spread at entry/exit + $7/lot commission (FX about 0.6-0.7 bp; gold $0.07/oz).

**Danger events** (from owned schedules, known in advance):
- **red:**
  - FOMC decisions;
  - Fed Chair speeches/testimony;
  - for EURUSD, ECB decisions;
  - for USDJPY, BoJ decisions (if inside the session);
- **orange:**
  - Fed Governor/VC policy speeches;
  - high-importance US releases.

**Danger day:**
- a red or orange event scheduled between 08:00 and 16:30 London;
- or a UK holiday;
- or (USDJPY) a Japanese holiday.

**Versions:**

| ID | Rule |
|---|---|
| A | Every day |
| B | Skip danger days |
| C | Every day, but exit at market 30 minutes before any red/orange event scheduled while the trade is open (the "keep scanning" rule) |
| D | B + C |

**Control:** random skips with B's skip rate (1,000 seeds).

## Tests (pooled over the 3 instruments; Holm across 3)

- **T1:** mean R on clear days > mean R on danger days (A's trades), one-sided Welch.
- **T2:** C − A per trade (paired, the same trades) > 0, one-sided t-test.
- **T3:** D mean net R > 0, one-sided t-test.

**Also required for T3:** positive in at least 4 of 6 years, and the decay gate (2019 + 2020 > 0).

**Interpretation:**
- **T1/T2 pass:** the danger scan genuinely protects (risk value).
- **T3 pass:** the scanned plan is a discovery-stage strategy → one-shot V1 2021-2023 (US calendar available) before anything else.
- **B vs the random control** is reported: if B ≤ the control's 95th percentile, the gain is just from trading less.

**Reported:**
- per instrument;
- per year;
- win rate;
- average win/loss in R;
- the biggest win;
- the longest losing run;
- $ per year at $15 risk.

## No rescue

All windows, the 0.5 × ADR20 stop/trail, the session times and the danger definitions are frozen.
