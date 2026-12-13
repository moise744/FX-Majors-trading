# PRE-REGISTRATION FXR-5: one-shot out-of-sample check of the CPI "same side" call, 2021-2024 (no prices)

Written 2026-11-29 after FXR-4 (row 6.171) and before computing any 2021-2024 number. Calendar consensus/actual and the Cleveland nowcast for 2021-24 were never used for this signal; FX prices are not touched.
- Signals frozen from FXR-4: G1 = Cleveland nowcast (reference month, latest known 5 minutes before 08:30 NY) − consensus; G2 = walk-forward Lasso (FXR-3 inputs, refit before each release on all earlier releases) − consensus. Fire when |G| ≥ 0.05.
- Test: over firing releases with actual ≠ consensus, share with sign(G) = sign(actual − consensus). Pass: > 50%, one-sided binomial p < .05 for G1 (the primary, no fitting); G2 reported as secondary.
- Also reported: firing count, tie rate, hit rate by |gap| tercile, and the same for core CPI with the core nowcast (descriptive).
- If G1 passes: a separate pre-registration for a single frozen trade rule on V1 2021-2023 prices.
