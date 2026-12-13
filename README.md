# FX & Gold Information Research

A pre-registered search for tradable edges in the major currency pairs (EUR/USD, USD/JPY, GBP/USD,
AUD/USD and others), gold and silver, run from September to December 2026.

The guiding question: *can public information (economic releases, forecasts, central banks,
positioning, news, flows) or price behaviour give an edge after real spreads, on years the rule
never saw?*

## What was found

| Result | Status |
|---|---|
| **Gold-ETF premium → silver over the next 5 days** | Passed its out-of-sample check (2006-2025); small |
| **USD/JPY on Japanese-holiday mornings** (fix-time flows) | Passed; small, about 15 trades a year |
| **Forecasters anchor on the previous release** | Held on unseen years (54%), but too weak to trade |
| **Central-bank surprise drift** | Positive but unproven (51 events) |
| Release-surprise anticipation, news mood, positioning extremes, real yields, PCA/Ornstein-Uhlenbeck stat-arb, Elliott waves, stacked chart setups, a first-passage probability model, a foundation forecasting model (Chronos) | No edge after costs |

Main lesson: from price and free public data, the chance that a trade reaches its target before its stop
sits at the coin-flip line; scheduled information is priced within about a minute. The few effects
that survived come from specific flows, not from chart patterns.

## How the research works

- **Pre-registration** of every study, including who the counterparty is and why they would lose
  (`reports/PREREG_*.md`).
- **Discovery years and sealed check years** (e.g. 2015-2020 discovery, 2021+ opened once per passing rule).
- **Real costs:** bar-level spreads plus commission; stops are honoured first when a bar touches both levels.
- **Data validation** against a second independent source before any study, and a point-in-time
  information archive (each item is used only from the moment it became public).
- **Ledgers:** candidates, nulls and artifacts in `reports/ledgers/`; the full log is in `RESEARCH_RULES.md`.

## Repository layout

| Path | Contents |
|---|---|
| `RESEARCH_RULES.md` | Research rules and the complete results log |
| `engine/` | Data loaders, sessions, cost models, significance tools |
| `scripts/` | One script per study, plus collectors for free public data |
| `research/movements/` | Movement catalogue with blind-coded case dossiers |
| `reports/` | Pre-registrations, results, ledgers, plain-language notes |
| `downloader/` | Downloader for free historical 1-minute FX quotes |
| `tests/` | Unit tests |

## Data (not included)

Price and third-party data are not in this repository. Scripts expect them under `data/`; the
downloader and collector scripts rebuild what is free to download.

## Disclaimer

Research only, not financial advice.
