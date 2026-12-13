"""MACRO-7: fundamental-vs-price GAP (the directive's core question: is the fundamental state ahead of price?).

MACRO-6 showed commodity moves are contemporaneously priced (corr +0.6) with no forward lead. This tests the residual:
  gap_t = (63d commodity log change) * beta_t - (63d currency-vs-USD log change), beta_t = rolling 252d OLS slope of the
  currency's 63d change on the commodity's 63d change, estimated using data up to t-1 only (causal).
  gap>0: commodity has risen more than the currency implies (currency 'behind').
PRE-REGISTERED expected sign POSITIVE (catch-up): sign(gap)*forward currency return over 20/60 days, weekly sampling,
CAD-vs-oil and AUD-vs-copper (JPY-oil excluded: no contemporaneous link, corr ~0). dev 2015-20 / val 2021-25-06 / oos 2025-07+."""
import os, sys
import numpy as np, pandas as pd

ROOT = os.path.join(os.path.dirname(__file__), '..')
sys.path.insert(0, ROOT)
from engine.features.significance import block_bootstrap_mean

M = r'C:\Users\USER\Desktop\MNQ-Futures-trading\data\external_macro'
ecb = pd.read_csv(os.path.join(ROOT, 'data', 'macro_fundamental', 'ecb_fx_daily.csv'), index_col=0, parse_dates=True)
oil = pd.to_numeric(pd.read_csv(os.path.join(M, 'fred_dcoilwtico.csv'), index_col=0, parse_dates=True).iloc[:, 0], errors='coerce').dropna()
oil = oil[oil > 5]
cop = pd.read_csv(os.path.join(M, 'copper_daily_full_history.csv'), index_col=0, parse_dates=True)['close'].dropna()
pol = pd.read_csv(os.path.join(ROOT, 'data', 'macro_fundamental', 'bis_policy_rates_daily.csv'), index_col=0, parse_dates=True).ffill()
print('MACRO-7c: signed spot return vs signed spot+CARRY (policy-rate differential x 60/365 days) and assumed 3bp round-trip cost')
for cname, comm, ser in [('CAD', 'oil', oil), ('AUD', 'copper', cop)]:
    y = np.log(ecb['USD'] / ecb[cname]); x = np.log(ser.reindex(ecb.index, method='ffill'))
    dy, dx = (y - y.shift(63)), (x - x.shift(63))
    beta = (dy.rolling(252).cov(dx) / dx.rolling(252).var()).shift(1)
    gap = (dx * beta - dy).shift(1)
    fwd = y.shift(-60) - y
    carry = ((pol[cname] - pol['USD']).reindex(ecb.index, method='ffill') / 100.0) * (84.0 / 365.0)  # ~60 trading days ~84 calendar days
    d = pd.DataFrame({'gap': gap, 'fwd': fwd, 'carry': carry}).loc['2015-01-01':].dropna().iloc[::60]
    sg = np.sign(d['gap'])
    spot = sg * d['fwd']; tot = sg * (d['fwd'] + d['carry']); net = tot - 0.0003
    for blk, lo, hi in [('dev', '2015-01-01', '2020-12-31'), ('val', '2021-01-01', '2025-06-30'), ('oos', '2025-07-01', '2026-12-31'), ('all', '2015-01-01', '2026-12-31')]:
        m = (d.index >= lo) & (d.index <= hi)
        from scipy import stats
        print(cname, blk, 'n=%d' % m.sum(), 'spot %+.4f' % spot[m].mean(), 'spot+carry %+.4f' % tot[m].mean(), 'net(3bp) %+.4f' % net[m].mean(),
              'hit(net) %.2f' % (net[m] > 0).mean(), 'p(net) %.3f' % stats.ttest_1samp(net[m], 0).pvalue)
