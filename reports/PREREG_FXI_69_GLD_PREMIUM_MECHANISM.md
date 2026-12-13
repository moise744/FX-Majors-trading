# PRE-REGISTRATION FXI-69: mechanism test for the GLD-premium family: does a premium predict CREATIONS (rising GLD tonnes) over the next 5 days? (2005-2025) (2026-11-22)

Written before any premium × tonnes statistic has been computed (FXI-48 tested tonnes → gold, not premium → tonnes).

## Mechanism (§17 stage E)

- When GLD trades at a premium, authorized participants profit by creating shares: they deliver bullion to the trust.
- If that is how the premium leads metal prices (buying to source bullion), then the premium must also predict a **rise in trust holdings** over the following days.
- No relation means the "AP buying" story is not the channel (the price result would then stand but be MECHANISM UNRESOLVED).

## Rules (frozen)

- **Signal:** `engine.gld_premium.zscore`.
- **Outcome:** Δ tonnes from day d+1 to day d+6 (the SPDR archive "Tonnes of Gold", US holidays dropped), as % of tonnes on d+1.
- **Control:** Δ tonnes from d to d+1.

## Test

- **Primary:** the z coefficient > 0, HAC (10 lags), one-sided p < .01 (strict, because the data are available for all years).
- **Also required:** positive in at least 14 of 21 years 2005-2025.

## Interpretation

- **Pass:** the AP-creation mechanism is supported for the whole GLD family (gold F9, silver F11, AUD F12).
- **Fail:** mechanism unresolved.

## No rescue

The construction is frozen.
