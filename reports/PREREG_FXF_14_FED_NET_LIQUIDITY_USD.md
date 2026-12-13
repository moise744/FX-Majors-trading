# PREREG FXF-14: Fed net liquidity → USD over the following week (two-era discovery)

**Written 2026-10-10, before any liquidity data was fetched for 2014-2019 or joined to FX prices.**

## Hypothesis and economic chain (§7)
1. **Information:** weekly change in US "net liquidity", NL = Fed balance sheet (WALCL) − Treasury General Account (TGA) − overnight reverse repo (RRP).
2. **Meaning:** more central-bank reserves in the system means more dollars supplied.
3. **Participants:** banks and funds with excess dollar cash buy foreign assets (portfolio rebalancing); dollar funding becomes cheaper.
4. **Currency implication:** rising NL → a weaker USD in the following week; falling NL → a stronger USD.
5. **Prior and staleness:** "net liquidity" became a popular market narrative in 2022-23 (mostly for equities). In MNQ (v23.77), NL was NULL for Nasdaq intraday and overnight. Its effect on the USD has not been tested in this repository (not in the Null Ledger or the 32 macro screens).

## Data and point-in-time rules
| Item | Source | First-known time used |
|---|---|---|
| WALCL (Wednesday level) | FRED (H.4.1) | Thursday 16:30 ET |
| TGA closing balance (daily) | Treasury fiscaldata DTS | Next business day 16:00 ET |
| RRP accepted (daily) | NY Fed markets API | Operation day 13:30 ET |

- **Decision time:** Friday 16:30 ET. Uses WALCL from that Thursday's release, TGA and RRP for Thursday (both known by Friday 16:00).
- **Disclosure:** WALCL comes from FRED's current vintage; H.4.1 totals are rarely revised (the same disclosure as MNQ v23.77).
- **NL_t** (USD billions) = WALCL_Wed − TGA_Thu − RRP_Thu. If a Thursday is a holiday, the last earlier business day is used.
- **Boundary checks before use:** TGA about $1.7-1.8 trillion in mid-2020; RRP about $2.2 trillion at end-2022; WALCL about $8.9 trillion in early 2022. Any mismatch stops the test.

## Signals (family of 2, Holm)
- **L1:** z of the 1-week change in NL, scaled by the standard deviation of 1-week changes over the prior 52 weeks (causal).
- **L2:** the same for the 4-week change.

## Outcome
- **USD index return** (the 7-pair `engine/usd_index.py`, bp) from **Sunday 17:30 ET to Friday 16:00 ET** of the following week. Flat over the weekend; no overlap.
- Weeks are skipped if any pair is missing.

## Periods (two-era discovery; 2024-25 untouched; 2026 sealed)
Sub-periods: 2015-17, 2018-19, 2020-21, 2022-23 (signal weeks with a decision Friday from 2015-01-02 to 2023-12-22). Warm-up data from 2014.

## Pass criteria (per signal)
- Spearman rho(signal, next-week USD) **< 0**, with the **same sign in all 4 sub-periods**;
- pooled one-sided p < .05 after Holm across L1 and L2.

## Trade version (descriptive, only if a signal passes)
EURUSD from Sunday 17:30 to Friday 16:00: long EURUSD if z > 1 (dollar weaker), short if z < −1. Costs as in FXC-1 (measured spreads, at least 1.0 pip all-in); swap charged; reported with and without swap.

## Falsification and checks
1. **Contemporaneous check** (standing lesson): rho of the signal with the **same** week's USD move, and the signal's lag-1 autocorrelation. A "lead" built purely from autocorrelation plus a contemporaneous relation is an artifact.
2. **Placebo:** 1,000 shuffles of the signal across weeks; real |rho| must exceed the 95th percentile.
3. **Mirror:** the opposite trade must lose.

## Verdict rules
- **PASS:** PROMISING. It then needs a frozen rule and one-shot V1 (2024-25).
- **FAIL:** NULL, logged; no rescue with other horizons or thresholds.

## Addendum (2026-10-10, before any data was joined to FX prices): data source change
FRED is unreachable from this machine (connection resets). All three NL components now come from **one PIT-clean source**, the Federal Reserve's own H.4.1 release (federalreserve.gov Data Download Program), as **Wednesday levels published together on Thursday 16:30 ET**:
- WALCL = `RESPPMA_N.WW` (total assets less eliminations from consolidation: the series FRED calls WALCL);
- TGA = U.S. Treasury, General Account (Wednesday level);
- RRP = reverse repurchase agreements: Others (Wednesday level; the ON RRP facility used in the usual net-liquidity measure).

The decision time stays Friday 16:30 ET. Rows dated after 2023-12-31 are dropped on load and never saved (2024-25 stays untouched). The DTS and NY Fed sources in the original text are no longer needed. Nothing else changes.
