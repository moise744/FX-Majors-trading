"""MACRO-15: the three classic FX factors (carry, momentum, value) across four ERAS, 8 currencies, monthly, cross-sectional long-short.

PRE-REGISTERED (before running; factors and signs are textbook, nothing tuned):
  CARRY : rank currencies by policy rate (BIS, prior month-end); long top-2, short bottom-2 (equal weight, dollar-neutral).      + expected
  MOM   : rank by 12-month change in currency strength vs EUR excluding the most recent month (12-1); long top-2, short bottom-2. + expected
  VALUE : rank by -(BIS narrow REER 36m change) lagged 2 months (cheap = long); long top-2, short bottom-2.                     + expected
  Returns: next-month change in strength vs EUR (ECB month-end fixings), spot only (carry income reported separately for CARRY).
  Eras (fixed in advance): 2000-2007, 2008-2014, 2015-2020, 2021-2026-08. Statistic: mean monthly L/S return, hit rate, annualised Sharpe,
  t-stat. Purpose: find out whether the 2015-2026 nulls are era-specific and whether any classic factor is stable across eras."""
import os, sys
import numpy as np, pandas as pd

ROOT = os.path.join(os.path.dirname(__file__), '..')
ecb = pd.read_csv(os.path.join(ROOT, 'data', 'macro_fundamental', 'ecb_fx_daily.csv'), index_col=0, parse_dates=True)
_a = pd.read_csv(os.path.join(ROOT, 'data', 'macro_fundamental', 'bis_policy_rates_daily.csv'), index_col=0, parse_dates=True)
_b = pd.read_csv(os.path.join(ROOT, 'data', 'macro_fundamental', 'bis_policy_rates_daily_dbnomics.csv'), index_col=0, parse_dates=True)
pol = _a.combine_first(_b)  # direct BIS (2014-06 ->) over DBnomics history (1946 ->)
reer = np.log(pd.read_csv(os.path.join(ROOT, 'data', 'macro_fundamental', 'bis_reer_narrow_monthly.csv'), index_col=0, parse_dates=True))
CUR = ['USD', 'EUR', 'GBP', 'JPY', 'CHF', 'CAD', 'AUD', 'NZD']
lvl = pd.DataFrame({c: (-np.log(ecb[c]) if c != 'EUR' else pd.Series(0.0, index=ecb.index)) for c in CUR}).resample('M').last()
pol = pol.ffill().resample('M').last().reindex(lvl.index).ffill()[CUR]
reer = reer.reindex(lvl.index)[CUR]
fwd = lvl.shift(-1) - lvl
mom = (lvl.shift(1) - lvl.shift(12))
val = -(reer - reer.shift(36)).shift(2)
car = pol.shift(1)
ERAS = [('2000-2007', '2000-01-01', '2007-12-31'), ('2008-2014', '2008-01-01', '2014-12-31'), ('2015-2020', '2015-01-01', '2020-12-31'), ('2021-2026', '2021-01-01', '2026-12-31')]


def ls(sig):
    out = {}
    for d in sig.index:
        s = sig.loc[d].dropna()
        f = fwd.loc[d]
        if len(s) < 6 or f.isna().any() and f[s.index].isna().any():
            continue
        r = s.rank(method='first')
        top, bot = r.nlargest(2).index, r.nsmallest(2).index
        v = f[top].mean() - f[bot].mean()
        if np.isfinite(v):
            out[d] = v
    return pd.Series(out)


for name, sig in [('CARRY', car), ('MOM(12-1)', mom), ('VALUE(REER36)', val)]:
    r = ls(sig)
    cells = []
    for era, lo, hi in ERAS:
        x = r.loc[lo:hi]
        if len(x) < 12:
            cells.append('%s n/a' % era)
            continue
        t = x.mean() / (x.std() / np.sqrt(len(x)))
        cells.append('%s %+.2f%%/m t=%+.1f hit=%.2f SR=%+.2f' % (era, x.mean() * 100, t, (x > 0).mean(), x.mean() / x.std() * np.sqrt(12)))
    print(name)
    for c in cells:
        print('   ', c)
