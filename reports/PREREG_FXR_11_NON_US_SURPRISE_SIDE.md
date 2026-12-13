# PRE-REGISTRATION FXR-11: other currencies: can we call the side of their release surprises in advance?

Written 2026-11-29, after validating the Forex Factory calendar archive (DATA_QUALITY_REPORT) and before computing any hit rate below. The descriptive table used for validation printed each series' 2015-2024 share of beats (e.g. AUD and CAD employment 62-64%); this is disclosed: the base-rate signal S0 below is therefore partly seen, and only its one-shot 2021-2024 result can count.

## Counterparty block (§37)
- Statistical: is sign(our call) = sign(actual − forecast) more than half the time?
- Economic: forecasters of smaller economies anchor on past prints (Campbell & Sharpe 2009) and can be persistently biased (e.g. under-estimating employment).
- Counterparty: traders positioned on the published consensus.
- Wrong side, visible beforehand: a run of same-direction misses (bias), or a consensus far from the last print (anchoring).
- Prediction noise would not give: the same signal working in both periods.
- Execution: not tested here; any survivor needs its own FX-reaction gate and entry pre-registration.

## Universe (fixed)
Forex Factory high-impact, non-policy series of EUR, GBP, JPY, AUD, NZD, CAD, CHF with ≥ 60 releases having actual and forecast in 2015-2024: AUD Employment Change, AUD Unemployment Rate, AUD Retail Sales m/m, CAD Employment Change, CAD Unemployment Rate, CAD GDP m/m, CAD CPI m/m, CAD Core Retail Sales m/m, EUR German Flash Manufacturing PMI, EUR German Flash Services PMI, GBP CPI y/y, GBP Retail Sales m/m (12 series). Dates as written; ties (actual = forecast) excluded; the NFP 250k outlier rule does not apply here.

## Signals (fixed, causal)
- **S0 forecaster bias:** call "beat" if more than half of the prior 24 releases of the same series beat their forecast, "miss" if fewer than half; exactly half → no call.
- **S1 anchoring:** sign(forecast − previous). Unemployment rates keep their own sign (higher = higher).

## Tests
Discovery 2015-2020: per series × signal, one-sided binomial; BH over 24 cells; survivor: hit > 50%, q < .10, ≥ 20 calls. Pooled hit rate per signal reported. Survivors → one-shot 2021-2024 (pass: one-sided p < .05, Holm across survivors). The economic bar (≈ 65%, as for US releases) is reported, not gated.
