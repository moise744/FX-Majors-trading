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
CUR = ['USD', 'EUR', 'GBP', 'JPY', 'CAD']
Yc = pd.DataFrame({c: (-np.log(ecb[c]) if c != 'EUR' else pd.Series(0.0, index=ecb.index)) for c in CUR})
yl = yl[CUR].reindex(ecb.index, method='ffill', limit=5)
pairs = list(itertools.combinations(CUR, 2))
h=60
print('MACRO-13b diagnostics for LARGE>=2.5 (h=60): per-year, per-pair, and momentum baseline on the same observations')
rows=[]
for a,b in pairs:
    rel=Yc[a]-Yc[b]; diff=(yl[a]-yl[b]).shift(1)
    fwd=rel.shift(-h)-rel
    mom=(rel-rel.shift(60)).shift(1)
    d=pd.DataFrame({'pair':a+b,'sig':np.sign(diff)*fwd,'mom':np.sign(mom)*fwd,'big':diff.abs()>=2.5}).loc['2015-03-01':'2026-09-30'].dropna()
    d=d[d.big].iloc[::5]
    rows.append(d)
D=pd.concat(rows)
print('n=%d pair-dates' % len(D))
print('per-pair:', ' '.join('%s:%+.4f(n%d)' % (p,g.sig.mean(),len(g)) for p,g in D.groupby('pair')))
g=D.groupby(D.index.year)[['sig','mom']].mean()
print('per-year carry vs momentum-baseline:', ' '.join('%d:%+.3f/%+.3f' % (y,r.sig,r.mom) for y,r in g.iterrows()))
print('overall carry %+.4f  momentum-baseline %+.4f  diff %+.4f' % (D.sig.mean(), D.mom.mean(), (D.sig-D.mom).mean()))
