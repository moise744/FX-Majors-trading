"""MACRO-10: decompose the 63-day currency-reversal baseline found in MACRO-9 (price-layer, not fundamental).

MACRO-9: sign(-63d change of currency vs USD) * fwd 60d = +0.55% per 60 days pooled over 7 currencies.
Is it (i) USD-factor timing (all currencies vs USD move together), or (ii) genuine cross-sectional currency reversal?
PRE-REGISTERED decomposition (declared before running; expected: mostly (i)):
  USDF  : sign(-mean_c dy_c) * mean_c fwd_c          (bet on reversal of the common USD move)
  XSEC  : sum over currencies sign(-(dy_c - mean dy)) * (fwd_c - mean fwd)  averaged   (demeaned = USD-neutral cross-section)
  h=60 (as before) plus a horizon grid h in {20, 60, 120} for context, weekly sampling, blocks dev/val/oos, per-year."""
import os, sys
import numpy as np, pandas as pd

ROOT = os.path.join(os.path.dirname(__file__), '..')
sys.path.insert(0, ROOT)
from engine.features.significance import block_bootstrap_mean

ecb = pd.read_csv(os.path.join(ROOT, 'data', 'macro_fundamental', 'ecb_fx_daily.csv'), index_col=0, parse_dates=True)
CUR = ['EUR', 'GBP', 'JPY', 'CHF', 'CAD', 'AUD', 'NZD']
Y = pd.DataFrame({c: (np.log(ecb['USD'] / ecb[c]) if c != 'EUR' else np.log(ecb['USD'])) for c in CUR})
BL = [('dev', '2015-01-01', '2020-12-31'), ('val', '2021-01-01', '2025-06-30'), ('oos', '2025-07-01', '2026-12-31'), ('all', '2015-01-01', '2026-12-31')]
n = 63
for h in [20, 60, 120]:
    dy = (Y - Y.shift(n))
    fwd = (Y.shift(-h) - Y)
    usdf = np.sign(-dy.mean(axis=1)) * fwd.mean(axis=1)
    ddy = dy.sub(dy.mean(axis=1), axis=0)
    dfw = fwd.sub(fwd.mean(axis=1), axis=0)
    xsec = (np.sign(-ddy) * dfw).mean(axis=1)
    D = pd.DataFrame({'USDF': usdf, 'XSEC': xsec}).loc['2015-01-01':].dropna().iloc[::5]
    for name in ['USDF', 'XSEC']:
        cells = []
        for blk, lo, hi in BL:
            s = D.loc[lo:hi, name]
            if len(s) < 15:
                continue
            res = block_bootstrap_mean(list(s.values), block_size=max(3, h // 5 + 1), n_bootstrap=2000)
            cells.append('%s %+.4f(p%.2f,h%.2f)' % (blk, s.mean(), res.p_value, (s > 0).mean()))
        print('h=%d %s' % (h, name), ' | '.join(cells), flush=True)
    if h == 60:
        for name in ['USDF', 'XSEC']:
            g = D[name].groupby(D.index.year).mean()
            print('   per-year', name, ' '.join('%d:%+.3f' % (a, b) for a, b in g.items()))
