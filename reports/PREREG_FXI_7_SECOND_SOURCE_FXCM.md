# PRE-REGISTRATION FXI-7-FXCM: second-source reproduction of the Fed-speech volatility effect (2026-11-19)

Required by RESEARCH_RULES.md v6 §18.2 ("before any candidate is called PROMISING, its price results are reproduced on FXCM"). Written before any FXCM price beyond the FXE-8 2020 EURUSD/USDJPY files has been loaded, and before any FXI-7 measure has been computed on FXCM.

## What is reproduced

The three frozen FXI-7-family runs, unchanged except the price source:
- FXI-7 (2015-2020, full exclusion);
- FXI-7b (2015-2020, new speeches, high-importance exclusion);
- FXI-7-V1 (2021-2023).

On Dukascopy they gave +15.4% (n 50), +22.1% (n 47) and +15.2% (n 62) extra USD range in the hour after a policy-relevant Fed speech.

## Price source swap (the only change)

- FXCM public 1-minute candles (`data/second_source/fxcm/<PAIR>_<year>_w<week>.csv.gz`, fetched by `scripts/fetch_fxcm_second_source.py`, 2015-2023 only; 2024+ not fetched).
- The timestamp is read as UTC with month first (`%m/%d/%Y %H:%M:%S.%f`), which FXE-8 verified: aligned with Dukascopy at shift 0, while ±1 minute and ±1 hour both fail.
- The bars are converted to the corpus shape: close = BidClose, spread = AskClose − BidClose, and duplicates dropped. They then go through `detector.prepare`, which gives the same validity rules (rollover, weekend, frozen quotes, thin days).
- Everything else is identical: speeches, text scores, exclusions, control rules and seeds, windows, baselines, tests. Because controls are checked for market validity on the price source, a few controls may differ; this is reported.

## Pass rule (frozen)

- **R1:** each of the three runs gives a positive constant on FXCM with one-sided p < .05.
- **R2:** per-speech dY (speech minus controls) correlates with the Dukascopy value at ≥ 0.7 (Pearson, speeches present in both).
- **R3:** each FXCM constant lies within ±50% of its Dukascopy value.
- **Reproduced = R1 and R2 for all three runs.** R3 is reported; if it fails, the result is labelled "reproduced in sign, size source-dependent".

## Interpretation (stated now)

- **Reproduced:** the effect is not an artefact of one quote feed. The candidate may be called PROMISING for use, subject to V2 and the forward record.
- **Not reproduced:** the Dukascopy result is source-specific; the classification drops to EXPLORATORY until it is understood (a data-quality investigation, not a rescue).

## Limits

FXCM and Dukascopy are both dealer/ECN quote feeds, not exchange prints. Agreement shows the effect is a market feature, not a feed quirk, but both see the same interbank market.
