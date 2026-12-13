# PRE-REGISTRATION: Movement detector v1 (RESEARCH_RULES.md v6 §12), written 2026-11-15, before any detector code or catalogue exists

**What this is:** the frozen definition of a "meaningful movement" and of its matched controls, for the movement catalogue (§12) and the dossiers (§13).

**What it is not:** a hypothesis test. No trading rule, no direction prediction, and no explanation work happens until this file is frozen, the detector is built and boundary-tested, and the catalogue is complete. Any later change creates `PREREG_MOVEMENT_DETECTOR_v2.md`; v1 output is kept.

## 1. Data

- **Prices:** Dukascopy 1-minute bid with spread (owned). The mid price is bid + spread/2; minutes with a missing spread use that day's median spread.
- **Pairs:** the 7 USD majors (EURUSD, USDJPY, GBPUSD, USDCHF, USDCAD, AUDUSD, NZDUSD), each catalogued separately. Crosses come later (they need their own price download).
- **Period:** discovery only, **2015-01-01 → 2020-12-31** (§18.1). The detector may be applied to 2021-2025 only by a later pre-registered study using this frozen version. 2026 is never touched.
- **Clock:** UTC storage. The **FX day runs 17:00 → 17:00 New York** (DST-aware), and a day is labelled by its New York date at the close.
- **Excluded minutes:**
  - the rollover window 16:55-17:10 New York;
  - weekend minutes (Friday 17:00 to Sunday 17:00 New York);
  - frozen-quote stretches (≥ 30 consecutive minutes with an unchanged bid and ask inside an active session; MNQ standing check v23.122);
  - days with fewer than 1,000 valid minutes (holidays).

## 2. Volatility units (all causal: only data before the minute being scored)

- **Minute scale:** σ₁(t) = bipower volatility of 1-minute log mid returns over the previous **120 valid minutes**: (π/2) · mean(|r_{i}| · |r_{i−1}|), square-rooted. Bipower variation is robust to the jumps being searched for.
- **Daily scale:** R_d = median of the previous **20 FX days'** high-minus-low range of log mid.
- Sizes are reported in pips and in these units, so movements are comparable across years and pairs.

## 3. Three scales of movement

**S1 Jumps (minutes).**
- The Lee-Mykland statistic is L(t) = r₁(t) / σ₁(t).
- A jump is flagged when |L(t)| exceeds the 1% critical value of the maximum over n = 1,440 minutes per day (the Lee-Mykland Gumbel approximation: c_n = √(2 log n) − (log π + log log n) / (2√(2 log n)), s_n = 1/√(2 log n), threshold = c_n + s_n · (−log(−log 0.99))).
- Because σ₁ is scaled to a standard deviation (the π/2 factor), L is approximately N(0,1) without jumps, so the Gumbel constants need no extra √(2/π) factor: **threshold |L| > 4.61** (fallback α = 0.1%: 5.21). Consecutive flagged minutes with the same sign within 5 minutes merge into one jump.
- **Recorded:** start minute, number of minutes, total move, max |L|.

**S2 Intraday swings (hours).**
- A directional-change segmentation runs on log mid with threshold θ_d = **0.5 × R_d**, fixed per FX day.
- A swing is a segment from one confirmed extreme to the next with amplitude ≥ θ_d and duration ≤ 24 hours.
- **Recorded:** start (extreme time), end (next extreme time), confirmation time (when the reversal threshold was crossed; known later than the start), amplitude, duration, maximum retracement inside the segment.

**S3 Multi-day trends (days).**
- The same directional-change method runs on FX-day closes with threshold Θ = **2.5 × R_d** (R_d at the segment's start).
- A trend is kept when its duration is 3-30 FX days.
- **Recorded:** as for S2, in days.

**Each movement also stores:**
- pair, scale and direction;
- size in pips and in units;
- duration and path shape (the share of the move made in its largest single minute: near 1 means a jump, near 0 a grind);
- conditions before it: σ₁ percentile, the previous 5 days' trend, session (Tokyo / London / New York / overlap) and the spread percentile;
- what came after: the move over the next equal-length window (continued, held or reversed, measured only after the end).

## 4. Matched controls (mandatory, §12.2)

- For every movement, **3 controls** are drawn with **random seed 20261115**:
  - same pair and scale;
  - same weekday;
  - same start minute-of-day (±30 minutes);
  - start within ±8 weeks;
  - σ₁ (S1/S2) or R_d (S3) percentile within ±10 points;
  - a window of the same length that overlaps no movement of the same scale (with a buffer of one window length on each side).
- If fewer than 3 qualify, the shortfall is recorded, never filled with looser controls.
- Controls are catalogued and investigated exactly like movements.

## 5. Sampling for dossiers (§12.3)

- The catalogue keeps **every** detected movement.
- **Dossier sample:** a stratified random draw (seed 20261115) of **4 movements per pair × scale × year** (7 × 3 × 6 × 4 = 504 movements, plus their 1,512 controls). Strata with fewer than 4 movements are taken whole.
- The largest movements are not over-sampled. A separate "largest 1% per pair-year" list may be drawn later as its own labelled sample.
- Blind coding (§13.2) comes first for every dossier.

## 6. Sanity output allowed before freezing the catalogue

Counts of movements per pair, scale and year, and size distributions. These are descriptive only: no information is joined, no explanation is attempted, and nothing is tuned.

**Pre-declared adequacy band** (thresholds are NOT changed after seeing counts, unless a count is outside the band; then the band failure and the single pre-declared fallback are recorded):
- **S1:** 2-40 jumps per pair per month. Fallback if outside: α = 0.1%.
- **S2:** 1-6 swings per pair per FX day on average. Fallback: θ_d = 0.75 × R_d.
- **S3:** 5-25 trends per pair per year. Fallback: Θ = 3.5 × R_d.

## 7. Boundary tests before real data (§23)

On a hand-built synthetic minute series:
- one injected 40-pip jump on a quiet background: exactly one S1 jump at the right minute and sign;
- a smooth 3-hour rise of 2 × θ_d and a fall back: exactly two S2 swings with the right extremes, and a confirmation time after each extreme;
- a stepped multi-day trend: one S3 trend;
- a frozen-quote stretch: excluded;
- controls: none overlapping a movement, all matching weekday and minute-of-day.

## 8. Known limits (stated now)

- One venue's quotes (Dukascopy). Movements are re-checked on FXCM before any finding built on them is called PROMISING (§18.2).
- The start of an S2/S3 movement is defined after the fact: the extreme is only confirmed later. The catalogue stores both times. **Any later rule that acts on a movement may only use the confirmation time.**
- Thresholds are conventions, not discoveries. Robustness to the S1 α and the S2/S3 multiples will be reported in dossier-based studies, never tuned on them.
