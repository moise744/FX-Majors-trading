# PRE-REGISTRATION FXF-10: does recent market sensitivity to US jobless claims predict the SIZE of the next reaction? (watchlist/participation, two-era)

Written 2026-10-08 BEFORE computing.
- **Purpose:** the daily process (§8 steps 5-6) needs to know which releases deserve attention.
- **What it is:** a MAGNITUDE question (how big), not a direction or trade claim (§2 rule: magnitude is never presented as direction).
- **Prior:** FXF-3 showed the claims reaction strength rising by year (2020 -0.08 -> 2023 -0.41).

## Data
- **Claims:** first prints (ALFRED), release days 2013-2023; z-surprise as in FXF-3.
- **USD index:** reaction K = 08:29 -> 08:31 ET (7-pair mean signed return, Dukascopy 1-minute).
- **Baseline volatility:** B = the mean absolute USD index 2-minute move at 07:29-07:31 over the prior 20 releases (quiet-time noise).

## Sensitivity state (causal, before each release)
- S = -Spearman rho(z, K) over the prior 20 claims releases. A higher S means claims have recently been moving the USD in the expected direction.

## Tests (family of 2; Holm)
- **W1:** rho(S, |K| / B) > 0: high recent sensitivity predicts a larger next reaction relative to normal noise.
- **W2:** rho(S, |K| when |z| > 1) > 0: the same, for releases with a meaningful surprise.

## Two-era bar
- The positive sign in all four sub-periods (2015-17, 2018-19, 2020-21, 2022-23), with pooled Holm p < .05.
- **Result use:** watchlist ranking only. Not a trade.
