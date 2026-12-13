# PRE-REGISTRATION: Movement detector v2, scale S1 only (jumps), written 2026-11-15 before any v2 count exists

## Why a v2

v1 S1 failed its pre-declared adequacy band (§6 of v1: 2-40 jumps per pair per month):

- the frozen threshold 4.61 gave **124-180 per month** for the 7 pairs;
- the single pre-declared fallback 5.21 gave **80-120** (`research/movements/adequacy_v1.csv`).

By the v1 rules, S1 v1 is **failed and not used**.

Only counts were inspected (the descriptive output v1 §6 allows). No information was joined and no movement was examined.

**Diagnosis (stated before v2 is run):** v1 scales each minute by bipower volatility over the previous 120 minutes and ignores the strong time-of-day pattern of FX volatility. Minutes just after quiet periods (the London and New York opens, the 08:30 New York data minute) are therefore scored against a too-low "normal". Jump tests in the literature correct for this intraday periodicity (Andersen and Bollerslev 1997; Boudt, Croux and Laurent 2011, "Robust estimation of intraweek periodicity in volatility and jump detection"). v2 adds that one correction and changes nothing else.

## v2 definition (S1 only; S2 and S3 v1 unchanged and kept)

1. **Periodicity factor f(m)** for each minute-of-day m (New York clock, 0-1439):
   - the median of |r| at minute m over the previous **60 valid FX days** of the same pair (causal), divided by the mean of those 1,440 medians;
   - the factor for FX day d uses only days before d.
   - Weekday is not split (too few observations per cell).
2. **Standardised return:** u(t) = r(t) / f(m(t)).
3. **σ₁\*:** bipower volatility of u over the previous 120 valid minutes (as in v1, applied to u).
4. **L(t) = u(t) / σ₁\*(t).** A jump is |L| > **4.61** (unchanged), with the same same-sign merge within 5 minutes.
5. **Adequacy band unchanged:** 2-40 per pair per month.
   - Single fallback if outside: |L| > 5.21.
   - If the fallback also fails, **S1 is dropped from the catalogue** (recorded) and no v3 is attempted without the owner's agreement.

## Boundary tests before real data

- With a flat periodicity (f = 1), v2 reproduces v1 exactly on the v1 test series.
- Synthetic series where volatility is 4× higher in one fixed hour of every day, with no jumps: v1 flags many jumps at that hour, v2 flags none or almost none. One injected 40-pip jump inside a quiet hour is still found.

## Scope

7 USD majors, 2015-2020 only; the first 60 FX days per pair are warm-up and are not scored.
