# FX_MACRO_MODEL_MAP — Exchange-Rate Determination Models as Research Inputs

**Status:** deliverable 1 of 3 for the macro-first reactivation (2026-09-26). Written BEFORE any new backtest.
**Purpose:** convert economic theory into *testable state variables*, not to endorse any model. For every model: mechanism, variables, expected sign, horizon, assumptions, empirical weakness, data, whether it can be a point-in-time (PIT) state, and what would falsify it.

## 0. What the literature actually says (read first)

- **Meese & Rogoff (1983)** and a large follow-on literature: structural models rarely beat a random walk out of sample at short horizons. Rossi (2013, JEL survey) concludes the evidence is "not favorable to traditional economic predictors, except possibly the monetary model at very long horizons and UIRP at short horizons". Recent work finds predictability is *conditional* — on predictor (Taylor-rule and net-foreign-asset variables do best), horizon, sample, and a small number of estimated parameters (see Engel & West; Molodtsov/Wright-style Taylor-rule fundamentals evidence, Papell et al.).
- **Engel (2016, AER 106(2), 436-474)** documents two apparently contradictory facts: high-interest-rate currencies have high expected returns (UIP failure / carry) *and* high real-rate currencies are stronger than expected-rate paths imply. No standard model fits both.
- **Intermediary literature (BIS WP 590 Borio et al.; WP 592 Avdjiev-Du-Koch-Shin; Du-Tepper-Verdelhan 2018)**: covered-interest-parity deviations and the dollar are linked to bank balance-sheet cost and hedging demand — a funding/flow channel, not a "fundamental value" channel.
- **Consequence for this program:** economic truth ≠ empirical relationship ≠ tradable edge (directive §11). Every model below is a *hypothesis generator with a stated prior of weakness*. Our own history (FX_H45-53 all cost-rejected; FX_H52 magnitude only; the v18 macro program's price-impact nulls) says the same. We are searching for an edge, not for a reason to declare one.
- **Source hierarchy:** primary (central banks, national statistics, BIS, IMF, OECD) > peer-reviewed > working papers > commentary. Sources cited here should be re-verified before any model is used to build a state; I verified the Meese-Rogoff/Rossi/Engel/BIS-592/590 items via search this session; the rest are standard textbook references stated from established knowledge and flagged for verification when used.

## Common field key
Mechanism · Key variables · Expected FX relationship · Horizon · Assumptions · Known empirical weakness · Data required · PIT state? · Falsifier

---

## 1. Purchasing Power Parity (PPP; absolute and relative)
- **Mechanism:** goods arbitrage ties price levels; real exchange rate mean-reverts.
- **Variables:** CPI/PPI/tradables deflators, nominal rate, real rate (RER).
- **Expected:** currency with overvalued RER (relative to long-run mean) tends to weaken; reversion half-life 3-5 years (Rogoff 1996 "PPP puzzle").
- **Horizon:** multi-year; useless intraday. As a *state* only for slow valuation dimension.
- **Assumptions:** tradability, stable RER mean, no Balassa-Samuelson drift.
- **Weakness:** huge short-run volatility vs slow reversion; measurement of "fair" level unstable.
- **Data:** monthly CPI (vintage-light, rarely revised), OECD PPP; BIS RER indices.
- **PIT state?** Yes (valuation z-score with expanding-window mean; CPI seldom revised).
- **Falsifier:** RER z-score has no relation to 1-5y forward returns out of sample, or only in one regime.

## 2. Uncovered Interest Parity (UIP)
- **Mechanism:** expected depreciation offsets the interest differential.
- **Variables:** short rates, OIS/forwards, survey expectations.
- **Expected:** theory: high-rate currency depreciates. **Empirically the sign is often reversed (forward-premium puzzle → carry).**
- **Horizon:** 1-12 months; Rossi finds UIP possibly informative at short horizons.
- **Assumptions:** risk-neutral, rational expectations.
- **Weakness:** systematic rejection; Fama (1984) regression coefficient negative; crash risk.
- **Data:** policy/OIS rates by currency (need PIT market series; FRED OECD 3m rates failed to fetch earlier — retry), forwards.
- **PIT state?** Yes (market-observed rates are never revised).
- **Falsifier:** rate differential's sign/size vs forward return is unstable across sub-samples.

## 3. Flexible-price monetary model
- **Mechanism:** money supply/demand determine price levels, PPP holds → exchange rate = relative money vs relative output.
- **Variables:** M1/M2, real income, interest semi-elasticity.
- **Expected:** relatively faster money growth → depreciation.
- **Horizon:** long (Mark 1995; Rossi: best at very long horizons).
- **Weakness:** money aggregates unstable/redefined, heavily revised; QE broke money-rate link.
- **Data:** monetary aggregates (revised → vintage problem), GDP (revised).
- **PIT state?** Weak. Only if real-time vintages used (ALFRED/OECD MEI vintages); low priority.
- **Falsifier:** no cointegration with real-time data.

## 4. Sticky-price monetary (Dornbusch overshooting)
- **Mechanism:** prices sticky, so a monetary tightening lifts nominal rates and *appreciates* the currency beyond long-run level, then it depreciates toward it (overshoot).
- **Variables:** policy surprises, rate expectations (OIS), inflation differential.
- **Expected:** unexpected tightening → immediate appreciation, subsequent gradual expected depreciation. Eichenbaum-Evans (1995) found delayed overshooting, not immediate.
- **Horizon:** event window to months.
- **Weakness:** timing of peak effect disputed; identification of "surprise" requires high-frequency rate data.
- **Data:** central-bank decision timestamps, OIS/futures-implied rate changes.
- **PIT state?** Yes as *change in expected policy rate* (only event-level; state = cumulative pricing changes).
- **Falsifier:** rate-expectation surprises do not predict subsequent multi-week paths beyond announcement window.

## 5. Portfolio-balance model
- **Mechanism:** imperfect substitutability of assets → relative supplies of government bonds/foreign assets move risk premia and FX.
- **Variables:** net foreign assets, public debt, central-bank balance sheets (QE/QT), reserve holdings.
- **Expected:** larger relative supply of a currency's assets → weaker currency, via higher required premium.
- **Horizon:** quarters-years.
- **Weakness:** data revisions, slow-moving; identification vs monetary model.
- **Data:** IMF IIP/BOP, BIS, central-bank balance sheets (weekly, primary).
- **PIT state?** Partly (balance-sheet data timely; NFA quarterly & revised).
- **Falsifier:** net-foreign-asset changes carry no out-of-sample forecasting power (Gourinchas-Rey 2007 found some; must replicate).

## 6. Balance-of-payments / current-account approach
- **Mechanism:** persistent external deficits require depreciation or financing at higher premia.
- **Variables:** current account/GDP, trade balance, financial-account composition, FDI vs portfolio.
- **Expected:** widening deficit → weaker currency *unless* financed by stable inflows.
- **Horizon:** quarters-years; monthly trade data as event input.
- **Weakness:** reserve currencies (USD) run deficits with strength; sign regime-dependent.
- **Data:** national statistics (monthly trade; quarterly BoP), revised.
- **PIT state?** Partly; use release-date-stamped first prints and note revisions.
- **Falsifier:** current-account surprises unrelated to subsequent returns after controlling rates.

## 7. Balassa-Samuelson (productivity)
- **Mechanism:** faster tradables-sector productivity growth raises non-tradable prices, appreciating the real exchange rate.
- **Variables:** relative productivity, sectoral wages.
- **Expected:** higher relative productivity growth → real appreciation (long run).
- **Horizon:** years.
- **Weakness:** weak fit among developed floaters; data thin.
- **Data:** OECD productivity, KLEMS.
- **PIT state?** Slow structural dimension only; annual, revised.
- **Falsifier:** productivity differentials fail to explain RER trends post-2000.

## 8. BEER (Behavioural Equilibrium Exchange Rate)
- **Mechanism:** regress real rate on a fundamentals set (real rate diff, terms of trade, NFA, productivity, fiscal); deviation = misalignment.
- **Variables:** as listed (choice of set is a researcher degree of freedom).
- **Expected:** misaligned currency reverts toward BEER.
- **Horizon:** 1-3 years.
- **Weakness:** specification search; in-sample fit; unstable coefficients.
- **PIT state?** Possible only with fixed *ex-ante* specification and rolling estimation — we will not tune it.
- **Falsifier:** rolling-window misalignment does not forecast returns out of sample.

## 9. FEER (Fundamental Equilibrium Exchange Rate; Williamson)
- **Mechanism:** the rate consistent with internal and external balance (current account = sustainable capital flows).
- **Variables:** output gap, trade elasticities, target CA.
- **Weakness:** normative, requires elasticities/targets that are judgmental; not observable in real time.
- **PIT state?** No in pure form; use IMF EBA assessments only as *slow annotations* with publication dates.
- **Falsifier:** IMF-assessed over/undervaluation carries no predictive information.

## 10. NATREX and related (natural real exchange rate; DEER, etc.)
- **Mechanism:** medium-run RER from savings/investment dynamics and capital accumulation; trajectory to long-run stock equilibrium.
- **Weakness:** heavy structure, poor forecast record; treat as documentation of channels rather than a signal.
- **PIT state?** No. Informs which *structural factors* to track (dimension 14).

## 11. Taylor-rule / monetary-policy reaction functions ("Taylor-rule fundamentals")
- **Mechanism:** central banks set rates from inflation and output gap; currencies whose implied policy stance is tighter (relative to peers) appreciate as expected rates rise.
- **Variables:** inflation vs target, output gap/unemployment gap, neutral rate, current policy rate, market-implied path.
- **Expected:** relative Taylor-rule rate ↑ → currency stronger; the evidence (Molodtsov et al.; Engel-Mark-West 2008; Papell) is the *most favourable* among structural predictors, particularly at short horizons and few parameters.
- **Horizon:** 1-12 months.
- **Weakness:** neutral rate/output gap unobservable and revised; expectations already in prices; ZLB regimes.
- **Data:** CPI, unemployment (PIT first prints, vintage), policy rates, OIS curves, central-bank projections.
- **PIT state?** Yes, if using first-release data and PIT rate expectations; constructed as *implied policy pressure vs market pricing*.
- **Falsifier:** gap between Taylor-implied and market-implied rate path has no forecasting power for relative returns net of naive baseline.

## 12. Risk-premium models (time-varying premia, habit, long-run risk, disaster risk)
- **Mechanism:** FX expected returns compensate for risk; carry is compensation for crash/liquidity risk (Lustig-Roussanov-Verdelhan).
- **Variables:** VIX/vol regime, funding liquidity, global factor exposure, term premium.
- **Expected:** high-yielders (AUD, NZD) underperform in risk-off; safe havens (JPY, CHF, USD) gain.
- **Weakness:** risk factors ad hoc; premia unobservable; Engel's paradox unresolved.
- **Data:** VIX/VXN/GVZ/VIX3M, credit spreads (ICE BofA coverage limited), equity vol; all market-priced/never revised.
- **PIT state?** Yes (risk-regime dimension).
- **Falsifier:** regime variables explain contemporaneous moves only, no forward information.

## 13. Currency carry (rate differential / forward-premium trade)
- **Mechanism:** earn interest differential; compensated by crash risk (Brunnermeier-Nagel-Pedersen 2008).
- **Variables:** rate differential, forward points, realized/implied vol, positioning.
- **Expected:** positive drift with negative skew; fails in vol spikes.
- **Horizon:** months; sub-daily is not the natural horizon.
- **Weakness:** already in our earlier work (FX carry BLOCKED for data at v22.453); costs and drawdown asymmetry.
- **Data:** forward points or OIS-implied differentials (need PIT).
- **PIT state?** Yes.
- **Falsifier:** risk-adjusted carry after real spreads and vol-scaling not positive across dev and validation.

## 14. Terms-of-trade / commodity exposure
- **Mechanism:** commodity price changes shift export income (CAD/oil, AUD/iron ore-coal, NZD/dairy, NOK n/a); commodity currencies co-move with their basket (Chen-Rogoff 2003).
- **Variables:** country-specific commodity indices, TOT indices, Chinese demand indicators.
- **Expected:** TOT improvement → appreciation; better as contemporaneous than predictive.
- **Weakness:** commodity currencies are also risk-on/carry proxies; contemporaneous-vs-lead problem.
- **Data:** futures/spot (need acquisition), national TOT (revised).
- **PIT state?** Yes for market prices; official TOT lagged.
- **Falsifier:** commodity change adds nothing beyond risk-regime variable.

## 15. Global risk / safe-haven / dollar cycle
- **Mechanism:** flight to quality; dollar as global funding/invoicing currency (Gopinath); broad-dollar strengthens with tighter global financial conditions.
- **Variables:** VIX, US real yields, credit spreads, global liquidity, DXY-type index.
- **Expected:** risk-off → USD, JPY, CHF up vs AUD/NZD/CAD (sign of JPY depends on regime).
- **Weakness:** regime changes (JPY behaved differently when Japan is the funding source and BoJ policy shifts).
- **PIT state?** Yes.
- **Falsifier:** unstable sign across periods (we already saw this in weekly-horizon FX tests v22.452).

## 16. Capital-flow / financial-intermediation (dollar funding, CIP basis, portfolio flows)
- **Mechanism:** intermediary balance-sheet constraints and hedging demand move the cross-currency basis and the dollar (Avdjiev et al. BIS WP 592; Borio et al. WP 590; Du-Tepper-Verdelhan 2018).
- **Variables:** cross-currency basis (needs data), bank leverage, TIC/portfolio-flow data, FX hedging demand of institutions.
- **Expected:** stronger dollar ↔ more negative basis ↔ tighter funding.
- **Weakness:** basis data proprietary; quarter-end effects.
- **PIT state?** Yes if basis data available; otherwise proxy via funding-stress indicators.
- **Falsifier:** basis/funding stress does not lead FX returns.

## 17. Modern macro-financial models (SVAR, DSGE, global VAR, high-frequency identification)
- **Mechanism:** identify structural shocks (monetary, demand, risk) and their FX impulse responses; Gürkaynak-Sack-Swanson-style high-frequency surprises.
- **Use here:** **not** estimating a DSGE. Use them to define *what a surprise is* (change in expected policy path around an event) and what horizon impulse responses take (days-weeks), informing state construction and event windows.
- **Weakness:** identification assumptions; in-sample.
- **PIT state?** Event-level pieces (OIS/futures moves around releases) are PIT-available.
- **Falsifier:** identified surprises produce no consistent multi-day response after costs.

---

## Cross-model synthesis for state construction
| Channel | Best-evidenced models | Use as state dimension |
|---|---|---|
| Policy stance & expected rates | 11, 4, 2 | Monetary policy / rate expectations |
| Risk & funding regime | 12, 15, 16 | Risk sensitivity / financial conditions |
| Real-value anchor | 1, 8 | Valuation (slow) |
| External position & flows | 5, 6, 16 | External balance, capital flows |
| Commodity/TOT | 14 | Terms of trade / commodity exposure |
| Structural growth | 7, 10 | Structural factors (slow) |

**Ranking of priors** (before seeing our data): (i) Taylor-rule/policy-expectations gap and risk-regime states have the best published record; (ii) carry works as risk compensation, not free money; (iii) PPP/BEER/monetary models are slow anchors, at best relevant at ≥1-year horizons; (iv) FEER/NATREX/DSGE inform structure, not signals.

**Known references (to verify on use):** Meese-Rogoff (1983 JIE); Rossi (2013 JEL, "Exchange Rate Predictability"); Engel-West (2005 JPE); Engel (2016 AER); Rogoff (1996 JEL PPP puzzle); Fama (1984); Brunnermeier-Nagel-Pedersen (2008); Lustig-Roussanov-Verdelhan (2011); Chen-Rogoff (2003); Avdjiev-Du-Koch-Shin (BIS WP 592); Borio et al. (BIS WP 590); Du-Tepper-Verdelhan (2018 JF); Gourinchas-Rey (2007); Eichenbaum-Evans (1995); Mark (1995).
