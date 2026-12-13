# Information Availability Ledger (RESEARCH_RULES.md v4 §5)

| Source | Observation period | Publication / first-known rule | Revision timing | Retrieval date | Verified how | Notes |
|---|---|---|---|---|---|---|
| Japan MoF weekly international securities flows (designated investors) | Week Sun-Sat | Published Thursday 08:50 JST the following week (MoF weekly schedule; verify per holiday weeks); use from Thursday 08:50 JST | Only the latest ~3 weeks of a copy are revised later, by <1% (verified against Internet Archive copies of 2021-12-05 and 2022-07-06) | 2026-10-07 | Vintage comparison, `data/flows/vintages/` | Current file is usable as first print for weeks older than about 4 weeks; disclose the small recent-week error |
| SNB weekly sight deposits | Week to Friday | File stamp "PublishingDate" (e.g. Monday 2026-10-05 10:00); use from Monday 10:00 Zurich | Not expected; to spot-check | 2026-10-07 | File header | Publication-time history before 2026 to verify |
| ALFRED (Philadelphia Fed survey; other US vintages) | Monthly | Release day 08:30 ET | Vintages held by ALFRED | 2026-10-07 | Retrieved vintages 2021-03-01 and 2023-03-01 | ADP has no ALFRED vintages before about 2025 |
| CFTC COT (TFF) | Tuesday positions | Friday 15:30 ET (holiday weeks later) | Rare | 2026-10-07 | Yearly zip reachable | — |
| Fed H.4.1 (WALCL = RESPPMA_N.WW, TGA, RRP Others) | Wednesday level, weekly | Thursday 16:30 ET (holiday weeks: same week, check calendar) | Totals rarely revised (current vintage used; disclosed) | 2026-10-10 | DDP package download (`lastobs=700`); boundary values match (TGA $1.66tn 2020-07-01; RRP $2.29tn 2022-12-28; WALCL $8.77tn 2022-01-05) | DDP downloads intermittently return 0 bytes; retry |
