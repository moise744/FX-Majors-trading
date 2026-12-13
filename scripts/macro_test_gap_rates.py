"""MACRO-8: the state-vs-price GAP for the RATE dimension (independent mechanism from commodities).

Idea: currencies whose policy stance has tightened more (relative to USD, over the last 63 trading days) than their
currency has appreciated are 'behind' -> catch-up. PRE-REGISTERED, same construction as MACRO-7 (no new tuning):
  state_c = 63d change of policy rate (c minus USD), in percentage points (BIS daily policy rates, dated facts)
  gap_c = beta_t * state_c - 63d log change of currency c vs USD, beta_t = rolling 252d causal OLS slope of the currency
  change on the state (through t-1); gap>0 -> currency 'behind'.  Expected sign POSITIVE (catch-up), h=20,60.
  Currencies EUR,GBP,JPY,CHF,CAD,AUD,NZD each vs USD; per-date statistic = mean over currencies of sign(gap)*fwd.
  Blocks dev 2015-20 / val 2021-25-06 / oos 2025-07+. Weekly sampling; non-overlapping 60d version reported too."""
import os, sys
import numpy as np, pandas as pd
from scipy import stats

ROOT = os.path.join(os.path.dirname(__file__), '..')
sys.path.insert(0, ROOT)
from engine.features.significance import block_bootstrap_mean

ecb = pd.read_csv(os.path.join(ROOT, 'data', 'macro_fundamental', 'ecb_fx_daily.csv'), index_col=0, parse_dates=True)
pol = pd.read_csv(os.path.join(ROOT, 'data', 'macro_fundamental', 'bis_policy_rates_daily.csv'), index_col=0, parse_dates=True).ffill()
pol = pol.reindex(ecb.index, method='ffill')
CUR = ['EUR', 'GBP', 'JPY', 'CHF', 'CAD', 'AUD', 'NZD']
n = 63
G, F = {}, {}
for c in CUR:
    y = np.log(ecb['USD'] / ecb[c]) if c != 'EUR' else np.log(ecb['USD'])
    st = (pol[c] - pol['USD'])
    dst = st - st.shift(n)
    dy = y - y.shift(n)
    beta = (dy.rolling(252).cov(dst) / dst.rolling(252).var()).shift(1)
    G[c] = (beta * dst - dy).shift(1)
    F[c] = y
BL = [('dev', '2015-01-01', '2020-12-31'), ('val', '2021-01-01', '2025-06-30'), ('oos', '2025-07-01', '2026-12-31'), ('all', '2015-01-01', '2026-12-31')]
for h in [20, 60]:
    cols = {}
    for c in CUR:
        fwd = F[c].shift(-h) - F[c]
        cols[c] = np.sign(G[c]) * fwd
    S = pd.DataFrame(cols).loc['2015-01-01':].dropna(how='all')
    S = S[(S.index <= '2026-09-30')]
    sig = S.mean(axis=1).dropna().iloc[::5]
    for blk, lo, hi in BL:
        s = sig.loc[lo:hi]
        res = block_bootstrap_mean(list(s.values), block_size=max(3, h // 5 + 1), n_bootstrap=3000)
        print('h=%d' % h, blk, 'n=%d' % len(s), 'mean=%+.4f' % s.mean(), 'hit=%.3f' % (s > 0).mean(), 'p=%.3f' % res.p_value, flush=True)
    print('   per-currency mean h=%d:' % h, ' '.join('%s:%+.4f' % (c, S[c].dropna().iloc[::5].mean()) for c in CUR))
    g = sig.groupby(sig.index.year).mean()
    print('   per-year h=%d:' % h, ' '.join('%d:%+.4f' % (a, b) for a, b in g.items()))
