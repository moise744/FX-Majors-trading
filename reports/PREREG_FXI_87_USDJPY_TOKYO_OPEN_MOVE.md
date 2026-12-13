# PRE-REGISTRATION FXI-87: does USD/JPY's move in the first 5 minutes of the Tokyo cash-equity session continue (ODM1-style), discovery 2015-2020 (2026-11-27)

**Why:**
- ODM1 (MNQ) is the only robust intraday edge in either programme: the move in the first 5 minutes of a cash-equity session continues, and it scales with the move's size (v23.194).
- FXF-16 tested the London 08:00 and NY 09:30 opens on FX (NULL).
- **The Tokyo equity open (09:00 Tokyo = 00:00 UTC, no DST) has never been tested for USD/JPY**, the currency most tied to Japanese equity hedging and exporter flows.

Written before any statistic of this construction. V1/V2 are untouched; the decay gate applies.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Economic | At the Tokyo open, Japanese institutions hedge equity and foreign-asset flows in yen and exporters/importers place orders; a large opening imbalance takes hours to clear |
| Counterparty | Faders of the opening move (short-term mean-reverters, banks warehousing the first orders) |
| Prediction a noise pattern would not make | (i) TOP-tier moves continue more than MID, and MID more than LOW (dose-response); (ii) the follow beats random directions on the same days |

## Rules (frozen; mirror of ODM1-T)

**Data:** Dukascopy USD/JPY 1-minute bid + spread, `detector.prepare` validity, 2015-2020 (asserted).

**Signal:** M = mid(09:04 close) / mid(09:00 open) − 1, Tokyo time. Tiers by the causal 1/3 and 2/3 quantiles of \|M\| over the prior 250 sessions.

**Trade (TOP tier):**
- enter in M's direction at the 09:05 open (ask for longs, bid for shorts);
- R = 0.25 × ADR20 (mean FX-day mid range, prior 20 days);
- initial stop 1R; chandelier trail 1R behind the best 1-minute close;
- exit at the latest 14:59 Tokyo;
- stop-first within a minute;
- costs = the real spread + 0.70 bp commission.

## Tests (Holm across 2)

- **T1:** TOP mean net R > 0, one-sided t-test, and above the random-direction 95th percentile (1,000 seeds, same days).
- **T2:** dose-response: mean gross R ordered LOW < MID < TOP (tested as a Spearman of tier vs gross R > 0, one-sided).

**Pass (T1 required):**
- Holm p < .05;
- positive in at least 4 of 6 years;
- the decay gate (2019 + 2020 > 0).

**Reported, descriptive:**
- a stop grid k ∈ {0.15, 0.25, 0.5} × ADR20 (the k is not selected here; selection, if any, needs a new pre-registration);
- gotobi days separately (the 09:55 fix);
- $/yr at $15 risk.

## No rescue

Times, tiers, R and costs are frozen. A pass → V1 2021-2023, one shot.
