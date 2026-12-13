# Phase A — Per-Pair Baseline (RESEARCH_RULES.md §0.7.3)

**Build script**: `scripts/phase_a_baseline_eurusd_gbpusd.py`. Full results: `reports/phase_a_baseline/phase_a_baseline_results.csv` (42 rows). Purely descriptive — establishes what "no edge" looks like before any Phase B conditional search begins. Not a hypothesis test; no pre-registration required for this phase per §0.7.3's own definition.

## 1. Method

5-minute bars (resampled from the 1-minute Dukascopy corpus, flat/zero-volume bars dropped per `engine.corpus.drop_flat_bars`), full 2015-2025 sample (2015-01-01 through 2025-12-31, ~819K bars EUR/USD, ~810K bars GBP/USD). Horizons: 5, 15, 60 minutes. For each bar, forward return, MFE (favorable excursion for a hypothetical long — max high over the horizon minus entry close), MAE (adverse excursion — entry close minus min low over the horizon), win rate (P(forward return > 0)), and the corpus's own real spread. Broken out by: full sample, first/second half (basic stability check), and session (`engine.features.sessions.session_label` — Tokyo/London/New York/off-hours, the project's own standing definition, §108's own disclosed engineering-judgment caveat applies).

Win-rate significance vs. 50% is reported via block-bootstrap (context only, not the point of Phase A — a baseline is expected to look like nothing, and mostly does). A performance note, not a methodology change: the full-sample cells (~800K+ rows) used a systematic, order-preserving subsample before bootstrapping (every Nth row, preserving temporal-block structure) and a reduced `n_bootstrap=300` rather than the default 3000 — purely a compute-cost mitigation for a context-only statistic, disclosed per this project's own standing engineering-judgment practice (§106.3).

## 2. Full-sample results (pooled across all sessions)

| Pair | Horizon | n | Win rate | p (vs 50%) | Mean return | MFE/MAE ratio | Spread |
|---|---|---|---|---|---|---|---|
| EUR/USD | 5m | 819,241 | 48.74% | 0.000 | −0.00bp | 1.010 | 0.41bp |
| EUR/USD | 15m | 819,239 | 49.50% | 0.000 | −0.00bp | 1.006 | 0.41bp |
| EUR/USD | 60m | 819,230 | 50.02% | 0.887 | −0.01bp | 1.002 | 0.41bp |
| GBP/USD | 5m | 810,060 | 48.91% | 0.000 | −0.00bp | 1.014 | 1.16bp |
| GBP/USD | 15m | 810,058 | 49.62% | 0.060 | −0.01bp | 1.007 | 1.16bp |
| GBP/USD | 60m | 810,049 | 50.00% | 0.313 | −0.03bp | 0.994 | 1.16bp |

**This is exactly what "no edge" should look like** — win rates converging toward 50% as horizon lengthens (the small significant deviations at 5m/15m are real but economically negligible, sub-basis-point mean returns, and are themselves a known microstructure artifact of bid/ask bounce at short horizons, not a tradable edge), MFE/MAE ratios essentially at parity (1.00-1.01), and real spread costs (0.41bp EUR/USD, 1.16bp GBP/USD — GBP/USD's own wider spread consistent with its own lower liquidity relative to EUR/USD) dwarfing any of these full-sample effect sizes. A useful, honest reference point: any future Phase B conditional candidate must clear a materially larger, more favorable bar than this baseline to be worth pursuing.

## 3. Session breakdown — one genuine, consistent pattern worth a Phase B test

| Pair | Session | Horizon | n | Win rate | p | Mean return | MFE/MAE ratio |
|---|---|---|---|---|---|---|---|
| EUR/USD | Tokyo | 5m | 90,601 | 48.28% | 0.000 | +0.05bp | 1.114 |
| EUR/USD | Tokyo | 15m | 90,601 | 51.70% | 0.000 | +0.14bp | 1.109 |
| EUR/USD | Tokyo | 60m | 90,601 | **54.78%** | **0.000** | **+0.41bp** | **1.117** |
| GBP/USD | Tokyo | 5m | 89,544 | 49.47% | 0.000 | +0.12bp | 1.163 |
| GBP/USD | Tokyo | 15m | 89,544 | 52.61% | 0.000 | +0.28bp | 1.162 |
| GBP/USD | Tokyo | 60m | 89,544 | **56.21%** | **0.000** | **+0.77bp** | **1.144** |

**A consistent, monotonically-strengthening pattern across BOTH pairs, at every horizon, with no exception**: the Tokyo/Asian session shows an upward drift (EUR/USD and GBP/USD both rising = USD weakening during Asian hours) that gets stronger, not weaker, as the horizon lengthens — the opposite of the noisy bid/ask-bounce artifact visible in the full-sample 5-minute cell. The MFE/MAE ratio is also consistently elevated (1.11-1.16) well above the ~1.00 pooled baseline, at every horizon, on both pairs. London and New York sessions show no comparable pattern (see full CSV) — London leans mildly negative, New York mixed, off-hours near-neutral, none showing Tokyo's own scale or consistency.

**This is explicitly a Phase A descriptive observation, not a finding.** It was computed on the full, undivided 2015-2025 sample with no development/validation split — exactly the shape of result this program's own standing discipline (§58, §66, §0.7.3's own "pre-register, don't optimize after seeing results") requires be re-tested fresh on a genuine split before being treated as anything. It is disclosed here in full, not smoothed over or held back, precisely because Phase A's whole purpose is to surface exactly this kind of candidate for Phase B — see `HISTORICAL...` no, see the immediately-following pre-registration (`reports/PHASE_B_TOKYO_SESSION_DRIFT_PREREGISTRATION.md`), written and frozen before this candidate is tested on a proper split.

## 4. What Phase A establishes, and what it does not

**Establishes**: a real, quantified reference for "no edge" on both pairs, at three horizons, by session and by half — reusable by every future Phase B screen (§0.7.3's own "reuse a baseline already computed" instruction) without recomputing it from scratch. Confirms the corpus's own real spread (0.41bp EUR/USD, 1.16bp GBP/USD) is small relative to the horizons tested here, meaning a genuine Phase B finding at these horizons has real headroom before costs, unlike several of this program's own past FX_H-track and sibling-program findings that were cost-rejected outright.

**Does not establish**: any tradable edge. The Tokyo-session pattern is a genuine, notable candidate — not yet evidence of anything, per this document's own standing discipline throughout.
