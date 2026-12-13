# PRE-REGISTRATION HV-FAMILY-v2: does a public, later-updated view beat the consensus on three more US releases? (2026-11-18)

Written **before** any of these three comparisons is computed.

**Motivation:** HV-CPI-v1 headline (EXPLORATORY: 83% of 12, Holm .12). Replication on independent releases is the strongest test of programme H (stale consensus, §2.3, §14). The Cleveland Fed nowcast already uses daily oil and weekly gasoline prices, so an "energy-added" CPI v2 would double-count; replication was chosen instead.

- **Discovery:** releases 2015-2020 only. V1 (2021-2023) is untouched.

## Counterparty block (§17)

As HV-CPI-v1. Forecasters submit days before the release; information that arrives later (a daily nowcast update, or the ADP report two days before payrolls) is not fully in the published consensus. Positions built on that consensus are the losing side when the print lands where the later information pointed.

**Prediction a noise pattern would not make:** the effect appears in releases whose later information is strongest (PCE, which follows CPI and PPI within weeks), and the hit rate rises with the size of the disagreement (reported).

## The three views (frozen)

| ID | Release | Our view | Consensus and actual | Disagreement threshold |
|---|---|---|---|---|
| R1 | Core PCE price index m/m | Latest Cleveland Fed "Core PCE Inflation" nowcast for the reference month (release month − 1), first_known before the release (date-only, 16:15 ET) | Calendar "Core PCE Price Index (MoM)" | \|view − cons\| ≥ 0.05 |
| R2 | GDP advance estimate (q/q saar) | Latest Atlanta Fed GDPNow for the quarter, first_known before the release | Calendar "GDP (QoQ) (Qn)" on the date of the BEA advance estimate (the first of the quarter's three releases) | \|view − cons\| ≥ 0.3 pp |
| R3 | Nonfarm payrolls | The ADP surprise (ADP actual − ADP consensus), released two days earlier, used as the sign of the expected payrolls surprise | Calendar "Nonfarm Payrolls" | \|ADP surprise\| ≥ 25k |

## Tests (per release; Holm across all 9)

- **H1:** share where sign(view − consensus) = sign(actual − consensus), among releases over the threshold and excluding actual = consensus. One-sided binomial test against 50%.
- **H2:** Spearman correlation of (view − consensus) with (actual − consensus) greater than 0 (one-sided); for R3, the ADP surprise with the payrolls surprise.
- **H3:** USD index 08:29 → 08:35 ET moves the view's way among the H1 releases (strong data means USD up). One-sided binomial test.

**Pass:** Holm p < .05 and the same sign in at least 4 of 6 years. Passes are EXPLORATORY and must be tested once on V1 2021-2023, together with HV-CPI-v1 headline, as one pre-registered confirmation.

## Limits (stated now)

- consensus formation times are unknown (scraped);
- R2 has about 23 advance releases in 2015-2020 (low power);
- R3: the ADP methodology changed in 2022 (outside discovery);
- nowcasts are date-only.

## No rescue

Views, thresholds and tests are frozen.
