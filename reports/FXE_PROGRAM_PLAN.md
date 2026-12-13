# FXE program plan: EURUSD + USDJPY (RESEARCH_RULES.md v5.0 §23), started 2026-11-09

Ranked by information value (what most reduces uncertainty about whether a tradable, small-account edge exists), after the inventory `FXE_PRIOR_WORK_INVENTORY.md`. Each study gets its own pre-registration with the counterparty block before any outcome is joined.

## Done
| ID | Study | Result |
|---|---|---|
| FXE-1 | Crowded yen carry (CFTC) x VIX shock -> USDJPY unwind | **Reversed**: USDJPY kept rising; crowding tracked the rate trend (v5.1) |
| FXE-2 | Treasury auction demand -> USDJPY / EURUSD after 13:00 ET | First minute real (rho −0.19); nothing after it (v5.2) |
| FXE-3 | BoJ decision digestion (USDJPY 1-3 days) | NULL: −8.7 / −5.5 pips; absorbed same day (v5.3) |
| FXE-4 | CTA breakout confluence (20/60/120-day), 1-3 days | NULL: +1.2 / −3.4 bp, below placebo (v5.4) |
| FXE-5 | Japanese fiscal/half-year end → yen buying | NULL, wrong sign: −59 pips, 2/8 (v5.5) |
| FXE-6 | Eurozone inflation information accumulation | BLOCKED (no free point-in-time first prints or release times) (v5.6) |
| FXE-7 | Volatility timing for $10 risk | Not run: no surviving signal to size (v5.7) |
| FXE-8 | Second-source infrastructure | Done: FXCM independent and agrees; HistData = Dukascopy copy (v5.8) |

## Queue (in order)
| # | Study | Counterparty (who must trade) | Why now | Data |
|---|---|---|---|---|
| ~~FXE-3~~ (done) | **Bank of Japan decision digestion** (USDJPY, 1-3 days after the statement and press conference) | Carry holders positioned for a dovish BoJ; Japanese institutions re-hedging | FOMC and ECB tested (null), the BoJ never; the BoJ surprised markets repeatedly in 2022-24 | BoJ meeting dates from boj.or.jp (to fetch, generic client name); announcement time is not fixed, so entry waits for the 15:30 JST press conference |
| ~~FXE-4~~ (done) | **Multi-lookback breakout confluence ("CTA trigger days")**: USDJPY / EURUSD closing beyond its 20-, 60- and 120-day extremes on the same day -> 1-5 day continuation | Trend-following funds whose rules force buying on those breaks | Independent prior (CTA literature); FXE-1 showed the trend beat the crowd in 2020-23. Strong era risk, so V2 2015-19 is decisive | Owned bars |
| ~~FXE-5~~ (done) | **Japanese half-year and fiscal-year end** (last 5 sessions of March and September) -> USDJPY | Japanese exporters and life insurers repatriating or hedging at book closing | Only gotobi was tested; low power (about 12 events in 6 years): descriptive unless large | Owned bars |
| ~~FXE-6~~ (blocked) | **Eurozone flash HICP information accumulation** (§5.1): German state CPIs released in the morning before the national and Eurozone flashes -> EURUSD | Rates traders repositioning for the ECB as the information arrives | The §5.1 design worked as a positive control for US data; Europe untested. Expected to be priced fast | State release times (Destatis), to collect |
| ~~FXE-7~~ (n/a) | **Volatility timing for the $10 risk** (engineering): use the supported magnitude results (event days, FX_H52 clustering) to set stop width and skip days | n/a (risk tool, not an edge) | Makes any surviving signal survivable at $500; only after a signal survives | Owned |
| ~~FXE-8~~ (done) | **Second-source infrastructure**: HistData.com 1-minute download with a generic client name, and a reproduction check of one earlier result | n/a | Required before any candidate is called PROMISING (§23 rule 2) | Free |

## Considered and not queued
- **FX_H49 streak reversal + ML filter:** the cleanest real gross effect (0.1-0.4 bp vs 0.4-0.9 bp cost), but formally closed after two rescue attempts; a third needs genuinely new information (e.g. tick-level order data), not a new model on the same bars.
- **Retail positioning, option-expiry strikes, order books:** not free historically (DATA-LIMITED).
- **Sub-minute release trading:** settled by FXF-8 (not capturable at retail latency).

## Honest prior
About 200 earlier tests found no intraday or daily direction edge on these pairs that survives costs. The expected outcome of each queued study is NULL. The value is in testing the remaining mechanisms properly and stopping when they are exhausted, not in finding something at any cost.
