# PRE-REGISTRATION FXI-28: neighbour-cross mean reversion only when the two central banks are policy-aligned (discovery 2015-2023, held-out V2 2024-2025) (2026-11-21)

**Origin, disclosed:** FXI-27 found AUDNZD/EURGBP 20-day mean reversion in 2015-2020; it weakened in V1 2021-2023. The idea of conditioning on policy alignment is motivated by economics (neighbour crosses range when the two central banks move together and trend when they diverge) **and** by having seen that 2022 (RBNZ hiking far ahead of the RBA) was AUDNZD's worst year. **Because V1 results were seen, 2015-2023 is the discovery period for this family (V1 labelled "inspected"), and the only held-out test is V2 (2024-2025), untouched by FXI-27/28.** The owner's "fundamentals as a filter for technicals" idea (2026-11-21), with the opposite-filter control required by lesson R20.

## Counterparty block (§17)

| Question | Answer |
|---|---|
| Economic | When both central banks move rates together, the relative-rate anchor holds and deviations are temporary flows; when one diverges, the cross re-prices to a new level (a trend) |
| Counterparty | Overextending momentum/macro flows in aligned regimes |
| What makes them wrong | Fading during policy divergence (the anchor itself moves) |
| Prediction a noise pattern would not make | The reversion is present when aligned and absent or reversed when divergent (the opposite filter) |

## Definitions (frozen)

- **Policy rates:** `policy_rates_v6.csv` (validated). Δ6_i(d) = r_i(d) − r_i(d − 182 days).
- **Divergence:** Dv(d) = |Δ6_A(d) − Δ6_B(d)| for the cross's two currencies (AUDNZD: AUD/NZD; EURGBP: EUR/GBP).
- **Aligned:** Dv ≤ 0.25 pp. Divergent: Dv > 0.25 pp.
- **Signal and outcome:** as FXI-27 (z over 120 FX days, F20 = the next 20-day log change).

## Tests (per cross; Holm across the 2)

- **T (aligned):** the HAC slope of F20 on z, using aligned days only, < 0 (one-sided).
- **Contrast (opposite filter):** the aligned slope < the divergent slope (bootstrap by 20-day blocks, 1,000 draws).
- **Discovery pass (2015-2023):** both T and the contrast with p < .05 after Holm, and the aligned slope negative in at least 6 of 9 years with aligned days.

**Held-out V2 (2024-2025), one shot, only if discovery passes:** the aligned slope < 0, one-sided p < .05, and the trade (fade |z| ≥ 1.5 on aligned days, assumed costs as in FXI-27) net > 0.

**Reported:** the shares of aligned days, and trade statistics aligned vs divergent (the opposite filter).

**Power:**
- discovery: about 2,200 days; the aligned share is stated after the counts (counts only);
- V2: 2 years, low (about 0.4), stated now.

## No rescue

The threshold (0.25 pp), the windows and the tests are frozen.
