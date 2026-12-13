# FXF-13 (descriptive check, declared 2026-10-08 before running): existing FX entry signals under the OWNER'S BRACKET vs random entries

**This does not re-test or rescue anything.** The signals below already failed their own pre-registered tests, and their verdicts are unchanged. The question is only whether the owner's risk structure changes the picture, and the check builds the harness every future candidate must pass (§15).

- **Bracket (EURUSD):** stop 40 pips (= $4 at 0.01 lot), target 80 pips (1:2), time stop 16:00 New York the same day; real bid/ask spreads plus 0.5 pip commission. If one bar touches both stop and target, the stop counts.
- **Signals:**
  - S1 = the CPI anticipation direction (FXF-11), entry 08:00 ET;
  - S2 = the payrolls anticipation direction (FXF-12), entry 08:00 ET;
  - S3 = following a strong first reaction (FXF-5, |zR| > 1), entry 08:32 ET.
- **Placebo:** the same entry times with random directions, 1,000 shuffles. A signal "beats random" only if its mean net exceeds the placebo's 95th percentile.
- **Data:** 2015-2023 (discovery data already used by these families; 2024-25 untouched).
