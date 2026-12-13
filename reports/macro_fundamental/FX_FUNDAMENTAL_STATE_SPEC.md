# FX_FUNDAMENTAL_STATE_SPEC — The Point-in-Time Currency State (8 currencies × 14 dimensions)

**Deliverable 2 of 3 (2026-09-26).** Defines an *explainable*, economically interpretable state. No arbitrary ML score, no optimized weights, no equal-weight composite. Depends on `FX_MACRO_MODEL_MAP.md` (dimension ↔ model links).

## 1. Principles
1. **State, not event.** A currency's state persists on non-release days; releases *update* it (accumulated evidence chain: Actual vs Expected vs Surprise vs Revision vs Policy implication vs Δ expected rates vs currency response).
2. **Each dimension is a signed, bounded reading** ∈ {strongly supportive, supportive, neutral, adverse, strongly adverse, unknown} with a numeric underlying variable, a stated sign rule fixed *before* results, and an explicit "unknown" (no forced values).
3. **Currency-specific.** Dimensions are common; the *variables and sign rules differ by currency* (§4). No identical model for all eight.
4. **No optimization of weights.** Dimension weights are not fitted. The state is a vector; any summary is a transparent count/ordering rule declared in advance, and dimension importance is *empirically discovered* (which dimensions relate to subsequent behaviour), not assumed.
5. **Point-in-time.** Every observation carries `event_time`, `release_time` (when public), `vintage`, and `first_print` flag. A state at day t uses only information with `release_time` < t. Revised data are used only through archived vintages; otherwise the first print is used, and revisions are logged as later *evidence updates*, never back-filled.
6. **Market-priced series are the cleanest inputs** (rates, OIS, VIX, dollar, commodity prices) — never revised. Official statistics need vintage discipline.
7. **COT and other lagged positioning** are context (release lag ≥3 days), never "current fundamental information".
8. **A ranking of currencies is not a trading signal** (directive §14).

## 2. The 14 dimensions
Each row: definition · primary variables (with PIT status) · model link · default sign rule (fixed ex ante; can be currency-specific).

| # | Dimension | Variables (PIT status) | Model link | Sign rule (expected support for currency) |
|---|---|---|---|---|
| 1 | Growth | GDP q/q (revised), PMIs (first print), retail sales, industrial production, nowcasts (first print) | 11,17 | stronger vs expectation/trend → supportive *if* policy is responsive |
| 2 | Inflation | headline/core CPI (rarely revised), PCE/HICP, wages, expectations (survey/breakevens, market) | 11,2 | above target & persistent → supportive via hawkish path; *but* commodity-shock inflation may be adverse; keep separate layers |
| 3 | Labour | unemployment rate, payrolls (revised), claims, wage growth, participation | 11 | tighter labour → hawkish → supportive |
| 4 | Monetary policy | policy rate, guidance, balance-sheet stance, reaction-function gap (Taylor implied minus actual) | 11,4 | more restrictive vs. peers/inflation gap → supportive |
| 5 | Rate expectations | OIS/futures-implied path (3-12m), 2y yields, surprise vs pricing | 4,17,2 | **change** in expected policy path is the signal; level is already priced |
| 6 | Fiscal | deficit/GDP, debt path, issuance, credibility (spreads to benchmark) | 5,17 | ambiguous; credibility loss → adverse. Slow; annotate |
| 7 | External balance | current account/GDP, trade balance, NFA, financing composition | 5,6 | improving/stably financed → supportive |
| 8 | Terms of trade | export/import price ratio, national TOT index | 14 | improving → supportive (commodity currencies) |
| 9 | Commodity exposure | relevant commodity prices vs own-currency basket (oil, iron ore, coal, dairy, gold) | 14 | rising own-commodity prices → supportive; consumer countries reversed (JPY, EUR energy) |
| 10 | Risk sensitivity | beta to global risk; safe-haven vs risk-currency role; regime = VIX/credit state | 12,15 | risk-off supports havens, hurts high-beta; sign is currency-specific |
| 11 | Capital/portfolio flows | TIC/portfolio flows, FDI, funding stress, CIP basis (data-permitting) | 16,5 | net inflows/tighter funding of own currency → supportive (USD) |
| 12 | Valuation | RER z-score (expanding mean), PPP gap, BEER-style gap (fixed spec) | 1,8 | overvalued → mild adverse; slow (≥1y horizon) |
| 13 | Financial conditions | financial-conditions indices, credit spreads, yield-curve slope, bank funding | 12,15 | tightening supportive for USD, adverse for high-beta |
| 14 | Structural | productivity trend, demographics, institutional/central-bank credibility, intervention regime, reserve-currency status | 7,10 | slow annotation, not a daily signal |

Each dimension is scored per currency as **level state** (where it is) and **direction state** (improving / stable / deteriorating over a declared trailing window); the two are kept separate because direction-vs-expectation is what markets price.

## 3. Currency-specific structural notes (which variables matter, where the sign rule differs)
- **USD**: reserve/safe-haven currency; global dollar funding; Fed path dominates; risk-off → USD up; US real yields (DFII10) and term premium matter. Tightening of global financial conditions is USD-supportive.
- **EUR**: fragmentation risk (periphery spreads), energy dependence (TOT-adverse when gas spikes), ECB path, German industrial cycle; policy divergence with Fed is the main driver.
- **GBP**: inflation persistence, labour-market tightness, BoE reaction function, fiscal credibility (gilt market stress, e.g., 2022), current-account deficit financing, productivity weakness.
- **JPY**: funding currency for carry; BoJ policy normalisation; intervention risk (MoF); energy importer (commodity-adverse); safe-haven behaviour has weakened when rate differentials dominate; sign of risk sensitivity is regime-dependent.
- **CHF**: safe-haven; SNB policy and FX intervention/negative-rate history; very low inflation; large current-account surplus; low sensitivity to domestic growth.
- **CAD**: oil/energy TOT; US growth and trade exposure; BoC path; housing/household debt; strongly correlated with USD-risk beta.
- **AUD**: China demand, iron ore/coal; RBA path; risk-on beta; terms-of-trade sensitivity; carry.
- **NZD**: dairy prices, China, RBNZ path (fast-moving), high household rate sensitivity; smaller/illiquid, higher spreads.

## 4. Relative currency layer
For pair X/Y and dimension d: `Δ_d(X,Y) = state_d(X) − state_d(Y)` on the ordinal scale, computed for both level and direction. Output: 8×14 heatmap and A−B difference matrix. **A ranking is descriptive**. Pair candidacy requires stated divergence in ≥ k *pre-declared* dimensions (k fixed ex ante) — otherwise "no candidate".

## 5. Point-in-time data map (available / to acquire)
| Source | Series | PIT quality | Status |
|---|---|---|---|
| FRED | DFII10, DGS2/DGS10, VIXCLS, VXVCLS, DTWEXBGS, oil, GVZ | market-priced, never revised (one DTWEXBGS exception) | **owned** (MNQ project; reusable) |
| CFTC COT | positioning | lagged (≥3 days) | owned; context only |
| Central banks | ECB/BoE/BoJ/SNB/BoC/RBA/RBNZ statements, decision dates, minutes, projections | dated primary | **acquire / registry exists** (`reports/macro_program/SOURCE_REGISTRY.md`) |
| National statistics / Eurostat | CPI, labour, GDP, trade | first print + vintage needed | partial (v18 verified 9 sources / 7 currencies) |
| OECD / IMF / BIS | RER indices, IIP, financial-conditions, EBA | dated but revised | acquire |
| Non-USD OIS/sovereign yields | policy expectations | market-priced | **gap** (FRED OECD 3m failed; retry / alternative) |
| Commodity prices | oil, iron ore, coal, dairy, gold | market-priced | partial |
| Calendar | release dates/times | scheduled | `data/econ_calendar/` (US CPI/NFP only) |

**Unavailable ≠ zero:** dimension cells lacking PIT data are marked `unknown` and excluded from any relative comparison, never imputed.

## 6. Outputs (research artefacts, not signals)
1. Weekly fundamental heatmap (8 × 14; level & direction).
2. Daily currency state (persisting; updated by evidence).
3. Relative currency map (A−B).
4. Pair watchlist (only where pre-declared divergence rule is met).
5. Research ledger (append-only; every hypothesis, expected sign, result, classification).

## 7. What states are tested against (after construction)
Relationship between **state/divergence** and subsequent FX behaviour, with the horizon *discovered empirically* over a grid of horizons (1d…3m) rather than imposed; both direction and magnitude; dev/validation split (FX program: dev 2015-20 / val 2021-25), year-by-year, neighbour-parameter robustness, real spreads. Naive baselines: random walk, carry-only, momentum-only, consensus-only. A state adds value only if it beats those out of sample, and only then is a price/regime layer (volatility, FX_H52 magnitude) and technical execution added.

## 8. Falsification and honesty rules
- Expected direction written *before* seeing results; changed hypotheses are new hypotheses.
- Weights never optimised; no dimension dropped/added after seeing results without logging.
- If no stable, out-of-sample, cost-surviving relationship exists, the result is a documented negative, per §26 discipline ("a well-documented no is real value").
