# PRE-REGISTRATION HV-CPI-v1: a house view for US CPI, and does it beat the consensus? (RESEARCH_RULES.md v6 §10; 2026-11-18)

Written **before** the house view is computed or compared with any consensus or actual value.

- **Discovery:** releases from 2015-01 to 2020-12 only. Years 2021-2023 (V1) and 2024-2025 (V2) stay held out.

## What is new

- FXF-11 asked whether the Cleveland Fed nowcast **versus the last print** predicts the release-window direction (44%, NULL).
- MNQ v23.58 showed that the surprise **against the nowcast** explains the reaction.
- **Not tested yet:** whether our view **minus the consensus** predicts the surprise (actual minus consensus) and the USD reaction. This is the §10.3 test, and the first test of programme H (stale consensus): the consensus is gathered days before the release, while the nowcast updates daily until the release.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Statistical | When our view of the next CPI print differs from the published consensus, is the actual print on our side more often than chance? Does the USD react in that direction? |
| Economic | Forecasters submit days before the release and anchor on the previous print; daily information (energy prices, earlier components) keeps arriving after their cut-off |
| Counterparty | Positions built on the consensus number; they lose when the print is on the other side |
| What makes them wrong | Late information the consensus has not absorbed |
| Execution | Not tested here. A pass would only show that the information exists; trading it needs the release-window speed studied in FXF-8 (the first minute is too fast for retail), or a position taken **before** the release, which is a separate study |
| Prediction a noise pattern would not make | The hit rate rises with the size of \|view − consensus\| (dose-response, reported) |

## The house view (frozen)

- **HV-raw:** the latest Cleveland Fed nowcast for the release's reference month with first_known before the release time (the nowcast is date-only: it is used from 16:15 ET of its date, so the release-day 08:30 value is the previous day's).
- **HV-adj:** HV-raw plus the mean of (actual − HV-raw) over the **previous 24 releases** (at least 12; causal bias correction).
- **Series:** headline CPI m/m and core CPI m/m (as published, % to 0.1).
- **Consensus and actual:** the investing.com calendar consensus and actual for "CPI (MoM)" and "Core CPI (MoM)" (the actual was verified against ALFRED first prints, v6.10).

## Tests (discovery 2015-2020; per series; Holm across all 6)

- **H1:** among releases with \|HV-adj − consensus\| ≥ 0.05, the share where sign(HV-adj − consensus) = sign(actual − consensus), excluding actual = consensus. One-sided binomial test against 50%.
- **H2:** Spearman correlation of (HV-adj − consensus) with (actual − consensus) is greater than 0 (one-sided).
- **H3:** among the H1 releases, the share where the USD index moved in the view's direction over 08:29 → 08:35 ET (mean USD-signed return over the 7 majors, `engine/usd_index.py`; hot CPI means USD up). One-sided binomial test against 50%.

**Reported, not tested:**
- accuracy (MAE) of HV-raw, HV-adj, the consensus and the last print;
- hit rate by size of the difference;
- by year.

**Pass:** Holm p < .05 **and** the same direction in at least 4 of 6 years. A pass is EXPLORATORY and must then be tested once on V1 (2021-2023).

## Limits (stated now)

- The investing.com consensus has an unknown formation time;
- CPI is rounded to 0.1, so ties are frequent;
- n is about 70 headline releases in 2015-2020 after the warm-up, which gives low power;
- the nowcast is date-only (conservative timing).

## No rescue

The inputs, bias window, threshold 0.05 and windows are frozen. A richer model (energy prices, components) is a later version with a new ID.
