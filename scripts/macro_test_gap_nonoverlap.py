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
from scipy import stats
print('NON-OVERLAPPING 60-day sampling (frozen n=63, beta=252), 12 phase offsets of 5 days')
for cname, comm, ser in [('CAD', 'oil', oil), ('AUD', 'copper', cop)]:
    y = np.log(ecb['USD'] / ecb[cname]); x = np.log(ser.reindex(ecb.index, method='ffill'))
    dy, dx = (y - y.shift(63)), (x - x.shift(63))
    beta = (dy.rolling(252).cov(dx) / dx.rolling(252).var()).shift(1)
    gap = (dx * beta - dy).shift(1)
    fwd = y.shift(-60) - y
    d = pd.DataFrame({'gap': gap, 'fwd': fwd}).loc['2015-01-01':].dropna()
    d['signed'] = np.sign(d['gap']) * d['fwd']
    res=[]
    for off in range(0,60,5):
        s_ = d.iloc[off::60]['signed']
        res.append((s_.mean(), stats.ttest_1samp(s_,0).pvalue, (s_>0).mean(), len(s_)))
    r=np.array(res)
    print(cname,'mean over offsets %+.4f' % r[:,0].mean(), 'offsets positive %d/12' % (r[:,0]>0).sum(), 'median t-p %.3f' % np.median(r[:,1]), 'hit %.3f' % r[:,2].mean(), 'n/offset %d' % r[0,3])
    # calendar-year, all data
    d['yr']=d.index.year
    yy=d.groupby('yr')['signed'].mean()
    print('  by year:', ' '.join('%d:%+.3f' % (a,b) for a,b in yy.items()))
