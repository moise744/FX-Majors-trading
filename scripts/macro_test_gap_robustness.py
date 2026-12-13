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
BL = [('dev', '2015-01-01', '2020-12-31'), ('val', '2021-01-01', '2025-06-30'), ('oos', '2025-07-01', '2026-12-31'), ('all', '2015-01-01', '2026-12-31')]
print('ROBUSTNESS GRID (MACRO-7b): frozen main = (n=63, beta window=252); all cells reported; h=60 only')
for cname, comm, ser in [('CAD', 'oil', oil), ('AUD', 'copper', cop)]:
    y = np.log(ecb['USD'] / ecb[cname])
    x = np.log(ser.reindex(ecb.index, method='ffill'))
    for n in [42, 63, 126]:
        for bw in [126, 252, 504]:
            dy, dx = (y - y.shift(n)), (x - x.shift(n))
            beta = (dy.rolling(bw).cov(dx) / dx.rolling(bw).var()).shift(1)
            gap = (dx * beta - dy).shift(1)
            fwd = y.shift(-60) - y
            d = pd.DataFrame({'gap': gap, 'fwd': fwd}).loc['2015-01-01':].dropna().iloc[::5]
            d['signed'] = np.sign(d['gap']) * d['fwd']
            cells = []
            for blk, lo, hi in BL:
                s = d.loc[lo:hi]
                res = block_bootstrap_mean(list(s['signed'].values), block_size=13, n_bootstrap=2000)
                cells.append('%s %+.4f(p%.2f,h%.2f)' % (blk, s['signed'].mean(), res.p_value, (s['signed'] > 0).mean()))
            print(cname, 'n=%d bw=%d' % (n, bw), ' | '.join(cells), flush=True)
