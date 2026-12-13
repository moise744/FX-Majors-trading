"""MACRO-11: do fundamental DIVERGENCE states predict FX MAGNITUDE (Question A), beyond simple volatility persistence?

PRE-REGISTERED (before results; motivated by the program's own finding that magnitude, not direction, is what is predictable):
  States per pair (X,Y): S1 = |63d change in policy-rate differential|  (policy divergence intensity),
                         S2 = |policy-rate level differential|          (carry-gap size).
  Target: forward 20-trading-day realized volatility (std of daily log changes of X/Y, ECB fixings).
  Control (naive baseline): trailing 20d and 60d realized vol of the pair. Test = per-date cross-sectional Spearman
  correlation of (target residual, state residual) after regressing BOTH on log trailing vol (cross-sectionally per date, 28 pairs);
  mean over dates (weekly sampling) with block bootstrap. Expected sign POSITIVE (more divergence -> more vol).
  Blocks dev 2015-20 / val 2021-25-06 / oos 2025-07+. States use dated policy rates only (no revision issue)."""
import os, sys, itertools
import numpy as np, pandas as pd
from scipy import stats

ROOT = os.path.join(os.path.dirname(__file__), '..')
sys.path.insert(0, ROOT)
from engine.features.significance import block_bootstrap_mean

ecb = pd.read_csv(os.path.join(ROOT, 'data', 'macro_fundamental', 'ecb_fx_daily.csv'), index_col=0, parse_dates=True)
pol = pd.read_csv(os.path.join(ROOT, 'data', 'macro_fundamental', 'bis_policy_rates_daily.csv'), index_col=0, parse_dates=True).ffill().reindex(ecb.index, method='ffill')
CUR = ['USD', 'EUR', 'GBP', 'JPY', 'CHF', 'CAD', 'AUD', 'NZD']
# currency strength vs EUR: EUR=0, USD = -ln(USD per EUR)
Y = pd.DataFrame({c: (-np.log(ecb[c]) if c != 'EUR' else pd.Series(0.0, index=ecb.index)) for c in CUR})
pairs = list(itertools.combinations(CUR, 2))
h = 20
ret = {p[0] + p[1]: (Y[p[0]] - Y[p[1]]).diff() for p in pairs}
R = pd.DataFrame(ret)
tv20 = R.rolling(20).std().shift(1)
tv60 = R.rolling(60).std().shift(1)
fv = R[::-1].rolling(h).std()[::-1].shift(-1)  # std of the NEXT h daily changes (t+1..t+h)
S1 = pd.DataFrame({p[0] + p[1]: ((pol[p[0]] - pol[p[1]]) - (pol[p[0]] - pol[p[1]]).shift(63)).abs() for p in pairs}).shift(1)
S2 = pd.DataFrame({p[0] + p[1]: (pol[p[0]] - pol[p[1]]).abs() for p in pairs}).shift(1)


def resid(v, x):
    b = np.polyfit(x, v, 1)
    return v - np.polyval(b, x)


def run(S):
    rows = []
    for d in ecb.index[(ecb.index >= '2015-06-01') & (ecb.index <= '2026-08-15')][::5]:
        f, s, a, b = fv.loc[d], S.loc[d], tv20.loc[d], tv60.loc[d]
        m = f.notna() & s.notna() & a.notna() & b.notna() & (a > 0) & (b > 0)
        if m.sum() < 20 or s[m].std() == 0:
            continue
        X = np.column_stack([np.log(a[m]), np.log(b[m])])
        def rs(v):
            A = np.column_stack([np.ones(m.sum()), X])
            beta, *_ = np.linalg.lstsq(A, v, rcond=None)
            return v - A @ beta
        rf, rsx = rs(np.log(f[m].values)), rs(s[m].values)
        rows.append((d, stats.spearmanr(rf, rsx)[0]))
    return pd.Series(dict(rows))


BL = [('dev', '2015-01-01', '2020-12-31'), ('val', '2021-01-01', '2025-06-30'), ('oos', '2025-07-01', '2026-12-31'), ('all', '2015-01-01', '2026-12-31')]
for nm, S in [('S1 |d63 policy diff|', S1), ('S2 |policy level diff|', S2)]:
    c = run(S)
    cells = []
    for blk, lo, hi in BL:
        s = c.loc[lo:hi].dropna()
        res = block_bootstrap_mean(list(s.values), block_size=8, n_bootstrap=2000)
        cells.append('%s %+.3f(p%.2f,h%.2f,n%d)' % (blk, s.mean(), res.p_value, (s > 0).mean(), len(s)))
    print(nm, ' | '.join(cells), flush=True)
    g = c.groupby(c.index.year).mean()
    print('   per-year', ' '.join('%d:%+.3f' % (a, b) for a, b in g.items()))
