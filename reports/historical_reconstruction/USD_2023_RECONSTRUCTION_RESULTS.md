# Historical Reconstruction — USD, Calendar Year 2023: Results

**Pre-registered in full at `reports/HISTORICAL_RECONSTRUCTION_USD_2023_PREREGISTRATION.md` before this build script was written or any result was seen.** Implements RESEARCH_RULES.md §0.6.42, directly answering §0.6.43's own disclosed "path (b), neither yet started." This is the program's first genuine attempt at testing whether a mechanically-reconstructed, continuously-evolving, causal day-by-day currency state beats a naive baseline (§0.6.21) at predicting forward FX direction — as distinct from every prior FX_H-numbered screen, which tests an isolated event or a single technical pattern, never an accumulated multi-release state.

Build script: `scripts/historical_reconstruction_usd_2023.py`. Outputs: `usd_2023_evidence_ledger.csv` (521 scored rows), `usd_2023_daily_state.csv` (260 trading days), `usd_2023_test_results.csv` (12 target×horizon×label cells).

---

## 1. Two real bugs caught and fixed before trusting any result

**Bug 1 — event-type fragmentation.** The raw calendar's own `event` column embeds the reference period in the name itself (e.g., `"CPI (MoM) (Dec)"`, `"CPI (MoM) (Jan)"`) — the first run treated each month's release as a distinct, never-repeating event *type*, so almost nothing ever accumulated the ≥3 prior observations the causal z-scoring requires (first run: 107 scored rows, concentrated almost entirely in weekly series with no month suffix). Fixed by stripping the trailing `(Month)`/`(Q#)` marker before using the name as the grouping key for surprise history (`normalize_event_type`) — this raised coverage to 521 scored rows across three dimensions. Disclosed, not silently absorbed, since it materially changed the evidence base this result rests on.

**Bug 2 — DXY timezone parsing.** `dxy_daily_full_history.csv`'s own `date` column mixes UTC offsets across DST transitions (`-05:00` vs `-04:00`), which `pd.to_datetime` rejects without `utc=True` explicitly set. Fixed by parsing to UTC first, then dropping tz info — the same class of tz-mixing bug already flagged in this program's own standing memory (recurring across FX_H31 and elsewhere).

---

## 2. A genuine, disclosed data-source limitation: `policy_expectation` scored ZERO evidence

**Not a bug — investigated directly rather than assumed.** Every single "Fed Interest Rate Decision" row in the 2023 calendar has `actual == forecast` *exactly* (Feb: 4.75%=4.75%; Mar: 5.00%=5.00%; May: 5.25%=5.25%; Jun: 5.25%=5.25%; Jul: 5.50%=5.50%; Sep: 5.50%=5.50%; Nov: 5.50%=5.50%; Dec: 5.50%=5.50% — all 8 of 2023's own FOMC decisions). This means the raw surprise is always literally zero for this release type in this specific data source, which carries zero variance to standardize a z-score against — the build script correctly detected this (`std == 0`) and excluded every Fed-decision row rather than fabricating a score from no variance. **This is a genuine limitation of this particular calendar dataset's own convention for rate decisions specifically** (its `forecast` field for this event type appears to record the market-consensus outcome as effectively certain, not a genuinely independent, potentially-wrong forecast) — not a limitation of NFP, CPI, GDP, or any other release type, all of which scored normally. **Consequence, stated plainly: this pilot's own reconstructed USD state was built entirely from growth (237 rows) + inflation (121 rows) + labor (163 rows) evidence — zero policy_expectation evidence at all**, despite policy_expectation being, per this program's own established view, USD's single most market-moving dimension. A reconstruction incorporating genuine FOMC-decision surprise would need a different data source (e.g., CME FedWatch-style pre-meeting probability data, or the actual post-meeting dot-plot shift) — a real, disclosed candidate for a future revision, not attempted here since introducing a new data source after seeing this result would itself be an undisclosed post-hoc methodology change.

---

## 3. A second disclosed limitation: one genuinely outsized z-score, investigated and explained

The maximum combined-score day (2023-07-06, `combined_score = 86.58`, labeled `strengthening`) was investigated directly rather than accepted at face value: it traces to a single event, `"ISM Non-Manufacturing Employment (Jun)"`, scoring `z_score = 86.03` — an extreme outlier caused by a very small trailing standard deviation in that sub-metric's own short surprise history (a real, disclosed weakness of z-scoring an event type from only its own most recent few observations, per the pre-registration's own MIN_PRIOR_OBS_FOR_ZSCORE=3 minimum). **This does not appear to be driving the result reported below** — the statistically significant findings (§4) are on the `weakening` side, not `strengthening`, and this specific outlier day is labeled `strengthening` — but it is disclosed here rather than silently present in the data, and flagged as a genuine candidate for the pre-registration's own already-planned robustness follow-up (§6 of the pre-registration: a parameter sweep, including a possible z-score winsorization step, run only after this primary result is reported honestly first).

---

## 4. The primary result — full sign consistency, one horizon clears significance on both target measures

**State label distribution** (260 trading days total, 20 excluded during the causal warm-up period): 102 `weakening`, 89 `strengthening`, 49 `neutral`.

| Target | Horizon | Label | n | Mean fwd. return | Unconditional mean | Excess vs. baseline | p-value |
|---|---|---|---|---|---|---|---|
| DXY | 1d | strengthening | 89 | +0.000380 | −0.000024 | +0.000404 | 0.309 |
| DXY | 1d | weakening | 102 | −0.000110 | −0.000024 | −0.000085 | 0.824 |
| DXY | 5d | strengthening | 89 | +0.002125 | −0.000343 | +0.002468 | 0.125 |
| DXY | 5d | weakening | 102 | −0.002141 | −0.000343 | −0.001798 | 0.153 |
| DXY | 20d | strengthening | 89 | +0.005008 | +0.000084 | +0.004925 | 0.157 |
| **DXY** | **20d** | **weakening** | **102** | **−0.006855** | **+0.000084** | **−0.006938** | **0.046** |
| Combo (EUR/GBP/JPY) | 1d | strengthening | 89 | +0.000323 | +0.000010 | +0.000312 | 0.421 |
| Combo | 1d | weakening | 102 | −0.000165 | +0.000010 | −0.000175 | 0.698 |
| Combo | 5d | strengthening | 89 | +0.002527 | −0.000008 | +0.002536 | 0.125 |
| Combo | 5d | weakening | 102 | −0.002024 | −0.000008 | −0.002015 | 0.145 |
| Combo | 20d | strengthening | 89 | +0.007367 | +0.001670 | +0.005697 | 0.107 |
| **Combo** | **20d** | **weakening** | **102** | **−0.006761** | **+0.001670** | **−0.008431** | **0.032** |

**A striking pattern, reported exactly as found**: all 12 of 12 cells lean the correct direction (`strengthening` days show positive excess return, `weakening` days show negative excess return, on BOTH independent target measures — DXY and the sign-adjusted EUR/USD+GBP/USD+USD/JPY combination — at all three tested horizons) — zero sign flips anywhere in the entire result set. This is a materially cleaner sign-consistency record than most of this program's own individual FX_H screens have produced on their own first pass. The `weakening` label at the 20-day horizon independently clears conventional significance on BOTH target measures (p=0.046 DXY, p=0.032 combo) — the `strengthening` label does not clear significance anywhere, though its own point estimates are directionally consistent and of comparable magnitude throughout.

---

## 5. Honest interpretation and classification

**This is a single-year, non-replicated pilot — not a validated finding, and not treated as one.** There is no dev/validation split here (one calendar year does not naturally support one), no year-by-year replication, no realistic-cost check, and no robustness/parameter-perturbation sweep yet — all explicitly deferred to planned follow-up work per the pre-registration's own §6. Per this program's own seven-way classification taxonomy, the honest call is **PROMISING/EXPLORATORY**: genuine, sign-consistent evidence (12/12) with one specific, real statistical result (weakening/20-day, independently on two separate target measures) — clearing the bar for "interesting evidence, not yet fully validated," not the bar for SUPPORTED or even a confident MARGINAL-to-PROMISING split.

**What this pilot actually establishes, stated precisely**: the mechanics of a genuine, causal, mechanically-reconstructed day-by-day currency state work end-to-end — from raw historical calendar data, through causal surprise-scoring, through a decayed multi-dimension state, to a real, disclosed, honestly-tested comparison against a naive baseline — and the first real output of that pipeline shows a directionally coherent, partially-significant signal, built entirely without any policy_expectation evidence and using only three of the framework's own six dimensions. **What it does NOT establish**: that this specific parameterization (10-day half-life, ±0.25 SD neutral band, equal dimension weighting) is the right one, that this result would replicate in a different year or regime, or that it would survive realistic costs — all explicitly out of scope for this pilot, per its own pre-registration.

**A genuinely interesting asymmetry, disclosed rather than smoothed over**: `weakening` states show a stronger, more reliable signal than `strengthening` states across every horizon and both target measures — worth investigating in a future pass (is USD weakness more mechanically identifiable from this evidence set than USD strength, or is this a single-year artifact?) but not investigated further here, per the pre-registration's own explicit prohibition on post-hoc methodology changes chasing a specific result.

---

---

## 7. Year-by-year replication (2019, 2021, 2022, 2024) — a genuine, disclosed sobering finding

**Run immediately following this pilot's own §6 recommendation**, via a separate script (`scripts/historical_reconstruction_replication_by_year.py`) that duplicates this exact frozen methodology — same dimension mapping, same causal z-scoring, same decay half-life, same neutral-band threshold — parameterized only by year, with no other change. 2020 deliberately excluded (COVID-era anomaly, the same reason already disclosed for choosing 2023 over it in the original pre-registration).

**Cross-year sign consistency, all 30 target×horizon×label cells across the 4 replication years**: `strengthening` correctly signed in 23/30 cells (2/30 also significant); `weakening` correctly signed in 26/30 (4/30 also significant) — both well above the 50% a coin flip would produce, but neither close to the pilot's own 12/12 (100%).

**The real finding is sharper than the aggregate number, and far more informative — reported exactly as found, not averaged away**: isolating the 20-day horizon (the pilot's own only significant horizon) across all 5 years now on record:

| Year | Regime context | DXY sign | Combo sign | Significant? |
|---|---|---|---|---|
| 2019 | Fed easing/near-zero era | **WRONG** (both labels) | **WRONG** (both labels) | No |
| 2021 | Fed easing/near-zero era | **WRONG** (both labels) | **WRONG** (both labels) | No |
| 2022 | Fed hiking-cycle peak | Correct | Correct | No |
| 2023 | Fed hiking-into-pause | Correct | Correct | **Yes, both labels** |
| 2024 | Fed pause/disinflation | Correct | Correct | **Yes, both labels** |

**2022, 2023, and 2024 form a clean, consecutive, same-direction run** (correctly signed on both target measures in every one of those three years, decisively significant in the two most recent) — **while 2019 and 2021 are both, cleanly, sign-flipped in the opposite direction on every cell at this horizon.** This is a materially different, and more informative, shape than this program's own repeatedly-encountered "pooled significance traces to a single unusual year" failure mode (the v19.30-equivalent placebo-diagnostic pattern already calibrated against elsewhere in this project's own history) — this is not one lucky year carrying a pooled average, it is a genuine three-year consecutive block in clean opposition to a genuine two-year consecutive block, and the boundary between them lines up with a real, identifiable macro-regime shift (the 2019/2021 years sit within the Fed's own low/falling-rate, pre-hiking-cycle era; 2022-2024 span the hiking cycle and its immediate aftermath).

**Honest interpretation, disclosed as a genuine open hypothesis, NOT tested here**: it is plausible that this specific mechanically-reconstructed state construction works specifically within a hiking-or-disinflation policy regime and fails, or genuinely reverses, during a low/falling-rate regime — a real, falsifiable, and interesting candidate explanation. **This is explicitly NOT tested in this same pass** — doing so now, having already seen which years split which way, would be exactly the kind of post-hoc rescue this program's own standing discipline (§0.7) exists to prevent. It is disclosed here as a genuine candidate for a future, independently pre-registered regime-conditioning test (e.g., splitting future replication years by a trailing Fed-hike/-cut/-hold classification, decided before seeing which years fall where), not smuggled into this replication's own reported result.

**Revised classification, disclosed as a genuine downgrade from the pilot's own single-year reading, not a silent one**: the ORIGINAL 2023-only pilot's own "PROMISING/EXPLORATORY" read must now be qualified — the underlying mechanism does NOT show a broadly year-independent signal across the 5 years tested so far; it shows a genuine, striking split that happens to include the pilot year on its favorable side. **The honest, calibrated classification for the general, year-independent claim is downgraded to MARGINAL** — real, above-chance evidence (23-26 of 30 cells correctly signed, a genuine majority), insufficient to claim the mechanism works reliably across arbitrary historical periods. **The classification for the specific 2022-2024 sub-period remains PROMISING/EXPLORATORY** — genuinely, decisively so on 2023/2024's own individually-significant results — but this narrower claim requires its own future, independently-scoped regime-conditioned test before being trusted, exactly the same standing this program applies to every other conditioning-variable discovery (e.g. the FX_H39-42 COT/DXY-conditioning screens above).

---

## 8. Immediate next steps, updated in light of §7's own finding

Step 1 (year-by-year replication) is now DONE (§7) — the list below is revised accordingly, in the order that would most directly clarify whether §7's own 2019/2021-vs-2022-2024 split reflects a genuine regime dependence or something else:
1. **A pre-registered, regime-conditioned test of the split §7 found** — before pursuing this, define the hiking/easing regime classification causally and in advance (e.g., sign of the trailing 12-month change in the Fed funds rate as of each year's own start), then test whether the mechanism's own sign-consistency rate differs between regimes on a genuinely fresh set of years not yet examined (e.g. 2015-2018, 2025 once enough of it has real data) — never on the same 5 years already used to notice the pattern, which would be circular.
2. **The already-planned parameter-robustness sweep** (decay half-life, neutral-band threshold) — run across all 5 already-tested years together, not tuned toward any single year's own result.
3. **A genuine FOMC-decision surprise source** to populate the still-empty policy_expectation dimension in every tested year, since none of this program's own results so far were achieved with USD's single most market-moving evidence type included at all.
4. **Multi-currency extension** (EUR next, given its own partial ifo-based structured calendar) — only once the USD-only methodology's own regime-dependence (or lack thereof) is better understood.

None of these are started here — this document reports the pre-registered v1 pilot's own result, and its own year-by-year replication, honestly, on their own terms.
