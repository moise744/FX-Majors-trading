"""MACRO-13: dose-response of the 2y differential LEVEL (carry-expectation) state.

Motivation (disclosed): MACRO-12 showed the level state negative in dev (2015-20) but positive in val/oos (2021+). In 2015-20 most
2y differentials were tiny (<1pp), so signal-to-noise was low. PRE-REGISTERED economic prediction (dose-response, fixed thresholds,
no search): the signed forward return should be POSITIVE and larger when |2y differential| is LARGE (>= 1.5pp; neighbour check >= 2.5pp)
and ~0 when SMALL (< 1.5pp), in EVERY block including dev. If large-differential is also negative/zero in dev, the flip is a regime
effect, not a signal-to-noise effect. Pairs among USD,EUR,GBP,JPY,CAD; h=20,60; weekly sampling; per-date mean over pairs in bucket."""
import os, sys, itertools
import numpy as np, pandas as pd

ROOT = os.path.join(os.path.dirname(__file__), '..')
sys.path.insert(0, ROOT)
from engine.features.significance import block_bootstrap_mean

ecb = pd.read_csv(os.path.join(ROOT, 'data', 'macro_fundamental', 'ecb_fx_daily.csv'), index_col=0, parse_dates=True)
yl = pd.read_csv(os.path.join(ROOT, 'data', 'macro_fundamental', 'yields_2y_daily.csv'), index_col=0, parse_dates=True)
CUR = ['USD', 'EUR', 'GBP', 'JPY', 'CAD', 'AUD']
Yc = pd.DataFrame({c: (-np.log(ecb[c]) if c != 'EUR' else pd.Series(0.0, index=ecb.index)) for c in CUR})
yl = yl[CUR].reindex(ecb.index, method='ffill', limit=5)
h = 60
print('MACRO-13d: FROZEN rule (|2y diff|>=2.5pp -> long higher-yielder, 60d) on the HELD-OUT currency CHF (pairs containing AUD only)')
rows = []
for a, b in itertools.combinations(CUR, 2):
    if 'AUD' not in (a, b):
        continue
    rel = Yc[a] - Yc[b]; diff = (yl[a] - yl[b]).shift(1)
    d = pd.DataFrame({'pair': a + b, 'spot': np.sign(diff) * (rel.shift(-h) - rel), 'carry': diff.abs() / 100 * h / 252, 'big': diff.abs() >= 2.5}).loc['2015-03-01':'2026-09-30'].dropna()
    rows.append(d[d.big].iloc[::60])
D = pd.concat(rows); D['total'] = D.spot + D.carry - 0.0003
from scipy import stats
print('n=%d non-overlap trades (pair-level, correlated)' % len(D))
for nm in ['spot', 'carry', 'total']:
    x = D[nm]; print(nm, 'mean %+.4f median %+.4f worst %+.4f hit %.2f' % (x.mean(), x.median(), x.min(), (x > 0).mean()))
print('p(spot>0)=%.3f p(total>0)=%.3f' % (stats.ttest_1samp(D.spot, 0).pvalue, stats.ttest_1samp(D.total, 0).pvalue))
print(D.groupby(D.index.year)[['spot', 'total']].agg(['mean', 'count']).round(4).to_string())
print(D.groupby('pair')['spot'].agg(['mean', 'count']).round(4).to_string())
