"""MACRO-9: naive-baseline check for the state-vs-price gap family (MACRO-7/8).

gap = beta*state - own 63d currency change.  The -own-change term alone is plain 63-day REVERSAL of the currency.
If reversal alone reproduces the result, the 'fundamental' state adds nothing (directive: must beat naive baselines).
Compares, on identical dates/currencies/horizon (h=60, weekly sampling):
  (A) reversal-only : sign(-dy) * fwd
  (B) state-only    : sign(beta*state) * fwd   (the fundamental leg alone; MACRO-6 / momentum-of-state)
  (C) gap           : sign(beta*state - dy) * fwd
  (D) incremental   : C minus A on the same dates (does adding the state change the outcome?)
Rates version (7 currencies) and commodity version (CAD~oil, AUD~copper). Blocks dev/val/oos. Frozen n=63, beta 252."""
import os, sys
import numpy as np, pandas as pd
from scipy import stats

ROOT = os.path.join(os.path.dirname(__file__), '..')
sys.path.insert(0, ROOT)
from engine.features.significance import block_bootstrap_mean

M = r'C:\Users\USER\Desktop\MNQ-Futures-trading\data\external_macro'
ecb = pd.read_csv(os.path.join(ROOT, 'data', 'macro_fundamental', 'ecb_fx_daily.csv'), index_col=0, parse_dates=True)
pol = pd.read_csv(os.path.join(ROOT, 'data', 'macro_fundamental', 'bis_policy_rates_daily.csv'), index_col=0, parse_dates=True).ffill().reindex(ecb.index, method='ffill')
oil = pd.to_numeric(pd.read_csv(os.path.join(M, 'fred_dcoilwtico.csv'), index_col=0, parse_dates=True).iloc[:, 0], errors='coerce').dropna()
oil = oil[oil > 5]
cop = pd.read_csv(os.path.join(M, 'copper_daily_full_history.csv'), index_col=0, parse_dates=True)['close'].dropna()
n, h = 63, 60
BL = [('dev', '2015-01-01', '2020-12-31'), ('val', '2021-01-01', '2025-06-30'), ('oos', '2025-07-01', '2026-12-31'), ('all', '2015-01-01', '2026-12-31')]


def parts(c, st_level_change):
    y = np.log(ecb['USD'] / ecb[c]) if c != 'EUR' else np.log(ecb['USD'])
    dy = y - y.shift(n)
    beta = (dy.rolling(252).cov(st_level_change) / st_level_change.rolling(252).var()).shift(1)
    bs = (beta * st_level_change).shift(1)
    gap = bs - dy.shift(1)
    fwd = y.shift(-h) - y
    return pd.DataFrame({'A': np.sign(-dy.shift(1)) * fwd, 'B': np.sign(bs) * fwd, 'C': np.sign(gap) * fwd})


def report(name, df):
    df = df.loc['2015-01-01':].dropna().iloc[::5]
    for blk, lo, hi in BL:
        s = df.loc[lo:hi]
        if len(s) < 15:
            continue
        pC = block_bootstrap_mean(list(s['C'].values), block_size=13, n_bootstrap=2000).p_value
        dd = s['C'] - s['A']
        pD = block_bootstrap_mean(list(dd.values), block_size=13, n_bootstrap=2000).p_value
        print(name, blk, 'n=%d' % len(s), 'A rev-only %+.4f' % s['A'].mean(), '| B state-only %+.4f' % s['B'].mean(),
              '| C gap %+.4f (p%.2f)' % (s['C'].mean(), pC), '| C-A %+.4f (p%.2f)' % (dd.mean(), pD), flush=True)


# rates: pool 7 currencies (mean of columns)
frames = []
for c in ['EUR', 'GBP', 'JPY', 'CHF', 'CAD', 'AUD', 'NZD']:
    st = pol[c] - pol['USD']
    frames.append(parts(c, st - st.shift(n)))
rates = sum(frames) / len(frames)
report('RATES(7ccy)', rates)
for c, ser, nm in [('CAD', oil, 'CAD~oil'), ('AUD', cop, 'AUD~copper')]:
    x = np.log(ser.reindex(ecb.index, method='ffill'))
    report(nm, parts(c, x - x.shift(n)))
