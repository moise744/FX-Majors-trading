# PRE-REGISTRATION FXI-7-V2: one-shot V2 (2024-2025) test of the Fed-speech volatility effect (2026-11-20)

Written **before** any 2024-2025 price has been computed on in this programme. Looked at so far for 2024-2025:
- the 224 speech texts (224/224 downloaded; scored only for counts);
- the reconstructed release schedule (`engine/info/us_schedule.py`, validated on 2024 at 98.2% and on 2023 at 98.4% exclusion agreement; RESEARCH_RULES.md 6.41);
- counts of surviving speeches: 2024 has 37 policy-relevant and 31 low-content; 2025 has 46 and 32.

V2 is the last held-out set before V3 (2026, sealed).

## What is tested

The same effect as FXI-7, FXI-7b, FXI-7-V1 and the FXCM reproduction: USD movement in the hour after a policy-relevant speech by the Fed Chair, a Vice Chair or a Governor is larger than at matched quiet times. Results so far: +15.4%, +22.1%, +15.2% on Dukascopy; +13.2%, +20.8%, +15.1% on FXCM. The effect is policy-specific, with no direction.

## Counterparty block (§17)

As in FXI-7. 2024-2025 adds a cutting cycle and a new administration's pressure on the Fed. A harder regime test: the policy debate moved partly away from Fed speeches.

## Rules: exactly FXI-7-V1, frozen, except

- **Speeches:** 2024-01-01 to 2025-12-31 (`data/text/fed_speeches/index_2024_2025.parquet`). ΔS uses the previous 10 policy-relevant speeches, including 2023 (causal).
- **Exclusion list:** the reconstructed high-importance schedule (`us_schedule`) for **both** years, so the two years are treated alike. The window is unchanged ([t − 2 h, t + 1 h]), for speeches and controls alike.
- **Prices:** Dukascopy from 2023-09-01, so the 60-day causal baselines exist; outcomes and controls only inside 2024-01-01 to 2025-12-31 (asserted; nothing reaches 2026).
- **Seed:** 20261122.

## Test (one shot)

- **T1-V2:** OLS of (Y − Y_c) on (V − V_c) with a constant, robust standard errors, over policy-relevant 2024-2025 speeches. **Pass:** constant > 0 with one-sided p < .05, **and** positive in both years (each re-estimated, evaluable if ≥ 8 speeches).
- **F1-V2:** the low-content constant must be smaller than T1-V2's, otherwise "not policy-specific" (no pass).
- **Sensitivity, not a gate:** 2024 alone with the owned calendar exclusion instead of the reconstruction.
- **Secondary, reported only:** tone change vs USD direction; Chair minus others.

**Power (stated now):** about 75-80 policy speeches with measures. With the effect seen so far (+0.15 log, residual sd 0.36), power is about 0.98; at half the effect, about 0.55.

## Interpretation (stated now)

- **Pass:** the effect holds in all three periods (discovery, V1, V2) and on two price sources. Classification stays SUPPORTED, now on V1 and V2. Next: the forward record (F) and a separate engineering study of whether a timing/risk use pays after costs.
- **Fail:** the effect weakened or vanished in 2024-2025. The candidate is downgraded to "SUPPORTED on V1 only, failed V2", and no use is built on it before the forward record decides.

## No rescue

No rule changes after the run. V2 cannot be reused for this family.
