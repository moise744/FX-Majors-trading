# PREREG FXR-25: PCA-residual statistical arbitrage (Avellaneda & Lee 2010) on 7 FX majors + gold + silver

Written 2026-12-11 before any result. Owner: "no other hunt? did you use advanced maths?". Novelty checked: earlier work
tested single neighbour crosses (AUDNZD/EURGBP, FXI-27/72) and the gold/silver ratio (FXI-33), never factor-hedged
residuals across the whole set.

## Method (frozen)
- Series: EUR/USD, GBP/USD, AUD/USD, NZD/USD, and 1/USDJPY, 1/USDCHF, 1/USDCAD (all "USD per unit of the other
  currency"), gold, silver. Dukascopy mid at the FX-day close (16:59 New York, Mon-Fri FX days).
- Each day t (from the 253rd day): PCA on the correlation matrix of the last 252 daily log returns. Eigenportfolio k has
  weights Q_k,i = v_k,i / sd_i; factor return F_k. Primary k = 2 factors; secondary k = 3.
- For each series i: OLS of its last 60 returns on the factor returns (with intercept) → betas, residuals. X = cumulative
  residuals; AR(1) X(n+1) = a + b X(n). Skip if b <= 0 or b >= 1 or the mean-reversion time 1/kappa > 30 days
  (kappa = -ln b × 252). m = a/(1-b), sd_eq = sqrt(var(error)/(1-b²)). Score s_i = -(m_i - mean over i of m)/sd_eq
  (the paper's centred, modified s-score).
- Rule (the paper's thresholds): open long the residual when s < -1.25, short when s > +1.25; close a long when s > -0.50,
  a short when s < +0.75. The position is 1 unit of series i hedged with -beta_k units of each eigenportfolio, weights
  updated daily; P&L(t+1) = side × (r_i(t+1) - Σ beta_k F_k(t+1)).
- Costs: every change in the weight on each series pays that series' median discovery half-spread plus commission
  (FX 0.35 bp a side; gold/silver $0.035/$0.0175 per oz a side converted to bp). Financing ignored (hedged, small).
- Book: the sum of all open residual positions each day, each at 1 unit of gross on its own series.

## Periods and pass rule
- Discovery 2015-2020 (the first 252 days are warm-up, so trading starts 2016). One-shot check 2021-2023 only if it passes.
- PASS (k = 2): net book daily mean > 0 with Newey-West t > 2 (one-sided), annualised Sharpe > 0.5, positive in at least
  4 of the 5 trading years, and better than the opposite rule (trading residual momentum with the same thresholds), which
  is the control.
- k = 3 reported as secondary only. No other thresholds, windows or factor counts after results.

## Counterparty block (§37)
- Statistical: do factor-hedged residuals mean-revert over days, after costs?
- Economic: idiosyncratic flows (a country's exporters, a central bank's intervention, a metal-specific squeeze) push one
  market away from what the common dollar and metals factors imply, and they fade when the flow ends.
- Counterparty: the one-off flow that needed liquidity (hedger, importer, intervention, ETF creation); we provide it.
- What makes them wrong: they are not wrong, they pay for immediacy; our risk is that the move was information (a
  policy change), which would make residuals trend, not revert.
- Decision-time evidence: the s-score at the 16:59 close; positions taken at that close.
- Testable prediction a noise pattern would not make: reversion of residuals (not of raw prices), stronger in fast
  mean-reversion (high kappa) series; the residual-momentum control must do worse.
- Execution: daily, at the close; costs as above; no latency issue.

## Amendment 1 (before any result)
Trading exactly at the close that produced the signal is not possible (the close must be observed first, and 17:00 NY
is the rollover with wide spreads). **Primary: the position decided at close t earns the return from close t+1 to
close t+2 (a one-day execution lag).** The same-close version is reported as an optimistic reference only.
