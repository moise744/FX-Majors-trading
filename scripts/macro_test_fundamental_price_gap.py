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
BL = [('dev', '2015-01-01', '2020-12-31'), ('val', '2021-01-01', '2025-06-30'), ('oos', '2025-07-01', '2026-12-31')]
out = []
for cname, comm, ser in [('CAD', 'oil', oil), ('AUD', 'copper', cop)]:
    y = np.log(ecb['USD'] / ecb[cname])
    x = np.log(ser.reindex(ecb.index, method='ffill'))
    n = 63
    dy, dx = (y - y.shift(n)), (x - x.shift(n))
    # causal rolling beta on data through t-1 (non-overlap ignored; estimation only)
    cov = dy.rolling(252).cov(dx)
    var = dx.rolling(252).var()
    beta = (cov / var).shift(1)
    gap = (dx * beta - dy).shift(1)
    for h in [20, 60]:
        fwd = y.shift(-h) - y
        d = pd.DataFrame({'gap': gap, 'fwd': fwd}).loc['2015-01-01':].dropna().iloc[::5]
        d['signed'] = np.sign(d['gap']) * d['fwd']
        for blk, lo, hi in BL:
            s = d.loc[lo:hi]
            if len(s) < 15:
                continue
            res = block_bootstrap_mean(list(s['signed'].values), block_size=max(3, h // 5 + 1), n_bootstrap=3000)
            print(cname, comm, h, blk, 'n=%d' % len(s), 'mean=%+.4f' % s['signed'].mean(), 'hit=%.3f' % (s['signed'] > 0).mean(), 'p=%.3f' % res.p_value, flush=True)
            out.append((cname, comm, h, blk, len(s), s['signed'].mean(), (s['signed'] > 0).mean(), res.p_value))
        g = d.groupby(d.index.year)['signed'].mean()
        print('   per-year', cname, h, ' '.join('%d:%+.3f' % (yy, v) for yy, v in g.items()))
pd.DataFrame(out, columns=['cur', 'comm', 'h', 'block', 'n', 'mean_signed', 'hit', 'p']).to_csv(
    os.path.join(ROOT, 'reports', 'macro_fundamental', 'macro7_gap_results.csv'), index=False)
