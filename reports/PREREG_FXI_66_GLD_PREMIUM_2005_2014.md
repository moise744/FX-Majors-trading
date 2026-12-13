# PRE-REGISTRATION FXI-66: independent-era check of the GLD premium → gold over 5 days lean (the F9 family) on 2005-2014 (2026-11-21)

**Record:**
- FXI-49 (2015-2020) post-hoc 5-day t 2.13;
- FXI-50 V1 2021-2023 PASS (t 1.88);
- FXI-51 V2 2024-2025 FAIL (t 0.15);
- forward F9.

2005-2014 has never been used for this family (the earlier GLD extracts started in 2015 / 2020-09 / 2023-09). An independent period, fixed before any 2005-2014 premium value is computed. F9 unchanged whatever happens.

## Rules (frozen; the FXI-50 construction)

- **Premium:** the GLD 4:15 pm premium/discount (SRC-73 archive). z vs the prior 60 rows, known from 09:30 NY on d+1.
- **Outcome:** gold mid (Dukascopy, validated 2003-2014) 09:30 NY d+1 → 09:30 NY d+6.
- **Control:** the 09:30 d → 09:30 d+1 return.

## Test

- **Primary:** the z coefficient > 0, HAC (10 lags), one-sided p < .05.
- **Also required:** positive in at least 6 of 10 years.

**Reported:**
- the non-overlapping 5-day trade at \|z\| > 1.5 (net of the spread + $0.07/oz);
- per year.

**Power:** about 2,450 days. At the V1 size, t ≈ 2.7.

## Interpretation

- **Pass:** two independent supporting periods (2005-14, 2021-23) vs one failure (2024-25) → still forward (F9), prior raised.
- **Fail:** prior lowered.

## No rescue

The construction is frozen.
