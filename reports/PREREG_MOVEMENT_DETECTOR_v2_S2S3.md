# PRE-REGISTRATION: Movement detector v2 for S2 (swings) and S3 (trends), written 2026-11-15 before any control or v2 count

## Why a v2: a logical flaw, found before any control was built

v1 builds S2 and S3 with directional change. That method **partitions the whole price path** into consecutive segments: every minute lies inside some segment, and every segment has an amplitude of at least θ by construction.

So two v1 rules cannot work:
- the §4 rule "a control window overlaps no movement of the same scale" can never be met;
- every DC segment counts as a "movement", so "movement versus no movement" has no meaning.

This was found by reasoning about the definition. **No control was drawn**, and the only S2/S3 output inspected was the count per pair and year (v1 §6). The amplitude distribution of the v1 segments has **not** been looked at.

Status: S1 is dropped (v1 and v2 both failed adequacy; `reports/PREREG_MOVEMENT_DETECTOR_v2_S1.md`). S2/S3 v1 segmentation is kept as the raw material.

## v2 definitions

**Meaningful movement.** A v1 DC segment whose amplitude |move_log| is at least **k × θ** of its own scale:
- **S2:** k = **3**, i.e. a move of at least 1.5 × the median daily range, completed within 24 hours.
- **S3:** k = **2**, i.e. at least 5 × the median daily range, within 3-30 FX days.
- Single pre-declared fallback, used only if the adequacy band fails: S2 k = 2.5, S3 k = 1.5.

**Adequacy bands** (per pair):
- S2: **0.02-0.5 meaningful swings per FX day** (about 5-125 a year);
- S3: **1-10 per year**.
- If the fallback also fails, that scale is dropped (recorded) and the owner is consulted.

**Quiet control.** For each meaningful movement of duration D (minutes for S2, FX days for S3), draw **3 controls** with random seed 20261115:
- same pair and scale, same weekday, start minute-of-day within ±30 minutes (S2; S3 windows start at an FX-day close);
- start within ±8 weeks of the movement start;
- volatility state at the start within ±10 percentile points (S2: the causal v1 σ₁ percentile within the pair-year; S3: the R_d percentile within the pair-year);
- **quiet:** the window's high-minus-low range of log mid is **below θ** of that scale, i.e. under half a normal day's range for S2 (under 2.5 days' range for S3);
- the window and a buffer of one window length on each side overlap no meaningful movement of the same scale.

Draws come from all candidate starts meeting the rules, without replacement. A shortfall is recorded, never filled with looser controls.

## Boundary tests (before real data)

- **Synthetic path with three DC segments of amplitudes 1θ, 2θ and 4θ:** only the 4θ one is an S2 meaningful movement at k = 3.
- **Control rules:** synthetic weeks with one big swing and quiet days. Controls are drawn only from the quiet days, on the same weekday and minute ±30, never overlapping the movement or its buffer; with seed 20261115 the draw is reproducible.
- **Shortfall:** when only 2 windows qualify, exactly 2 are returned and the shortfall is recorded.

## Unchanged

The data, period (2015-2020), exclusions, mid price, volatility units, the dossier sample design (v1 §5, now 4 meaningful movements per pair × scale × year with S2 and S3 only: 7 × 2 × 6 × 4 = 336 movements plus 1,008 controls), blind coding, and the confirmation-time rule.
