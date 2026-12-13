# PRE-REGISTRATION FXI-1: rule-based coding of the movement dossiers. Do information shocks come before or during big moves more than during quiet times? (2026-11-15)

Written **before** any surprise is computed for any case. Owner decision 2026-11-15: option 3 (a fixed rule codes the cases; no AI reading of historical items).

- **Data:** the item store, the dossier sample (`research/movements/sample_movements.parquet`, `sample_controls.parquet`) and the reveal index (`research/movements/dossiers/reveal/reveal_index.csv`).
- **Period:** discovery 2015-2020 only.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Statistical | Do big intraday swings (S2) contain more large US data surprises and central-bank decisions in, and just before, their window than time-matched quiet windows of the same pair? |
| Economic | New information that differs from expectations forces repricing of rate expectations |
| Counterparty | Holders of positions built on the consensus view, and liquidity providers who must re-quote; they are on the wrong side when the surprise arrives |
| What makes them wrong | A first print far from the consensus |
| Execution | Not tested here: this is a description of what surrounds moves, not a trading rule |
| Prediction a noise pattern would not make | (a) More notable surprises in movement windows than in **controls matched on weekday, time of day, nearby date and volatility**, so the release calendar is balanced. (b) The movement's direction agrees with the sign of the US surprise more than 50% of the time |

## Coding rule (frozen)

**Surprise series (core US list, fixed now).** Each is "higher = USD-positive" unless marked (−):
- Nonfarm Payrolls, Private Nonfarm Payrolls, ADP Nonfarm Employment Change, Unemployment Rate (−), Average Hourly Earnings (MoM);
- Initial Jobless Claims (−), Continuing Jobless Claims (−);
- CPI (MoM), Core CPI (MoM), Core CPI (YoY), PPI (MoM), Core PPI (MoM), Core PCE Price Index (MoM);
- Retail Sales (MoM), Core Retail Sales (MoM);
- ISM Manufacturing PMI, ISM Non-Manufacturing PMI, Philadelphia Fed Manufacturing Index, NY Empire State Manufacturing Index;
- Durable Goods Orders (MoM), Core Durable Goods Orders (MoM);
- Michigan Consumer Sentiment, CB Consumer Confidence.

**Standardised surprise:** z = (actual − consensus) / sd, where sd is the standard deviation of (actual − consensus) over that series' **previous 24 releases** (causal; at least 12 needed, otherwise the release is not scored). A **notable surprise** is \|z\| ≥ 1.

**Windows per case** (t0 = window start, t1 = window end):
- pre = [t0 − 24 h, t0);
- in = [t0, t1].

**Measures per case:**
- **A:** at least one notable surprise in `in`;
- **B:** at least one notable surprise in `pre`;
- **C:** a scheduled central-bank decision of the pair's two currencies in `in` (FOMC always; ECB / BoJ / BoE / SNB / BoC for the other currency; decisions of quality `scheduled` or `exact` only; the RBA and RBNZ date-only change events are excluded because their times are not exact);
- **S:** the net USD surprise in `in`, Σ sign × z over the scored core releases.

## Tests (S2 only; movements with at least one control)

The paired difference per movement is its value minus the mean of its controls. One-sided Wilcoxon signed-rank test; Holm across T1-T4.
- **T1:** A, movements more than controls.
- **T2:** B, more than controls.
- **T3:** C, more than controls.
- **T4 (direction):** among movements with \|S\| ≥ 1, the share whose price direction matches S, with the pair's USD side applied (USD-positive means USDJPY / USDCHF / USDCAD up and EURUSD / GBPUSD / AUDUSD / NZDUSD down). One-sided binomial test against 50%.

**Reporting:**
- by year and by pair;
- the share of movements with **nothing** (no notable surprise in pre or in, and no decision) versus the same share in controls;
- S3 is described only (it has almost no controls).

**Classification:** discovery evidence only (descriptive p-values). Any pass becomes a hypothesis to test forward in time (§18.3), never a trading rule.

**Known limits, stated now:**
- consensus exists for US releases only (non-US surprises are DATA-LIMITED);
- controls exist mainly in calmer regimes;
- the investing.com consensus is "as scraped" (verified only for actuals);
- 168 S2 movements in the sample; about 106 have 3 controls.

## No rescue

The series list, the 24-release scale, the \|z\| ≥ 1 cut and the windows are not changed after results. Any other variant is a new study ID.
