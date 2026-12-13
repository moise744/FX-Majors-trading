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
print('MACRO-13c: carry income + tail check for LARGE>=2.5 (h=60), non-overlapping by pair (every 60th obs), 2y differential as carry proxy')
allr=[]
for a,b in pairs:
    rel=Yc[a]-Yc[b]; diff=(yl[a]-yl[b]).shift(1)
    fwd=rel.shift(-h)-rel
    d=pd.DataFrame({'pair':a+b,'spot':np.sign(diff)*fwd,'carry':diff.abs()/100*h/252,'big':diff.abs()>=2.5}).loc['2015-03-01':'2026-09-30'].dropna()
    d=d[d.big].iloc[::60]
    allr.append(d)
D=pd.concat(allr); D['total']=D.spot+D.carry-0.0003
print('n=%d nonoverlap trades' % len(D))
for nm in ['spot','carry','total']:
    x=D[nm]; print(nm,'mean %+.4f median %+.4f p5 %+.4f worst %+.4f hit %.2f' % (x.mean(),x.median(),x.quantile(.05),x.min(),(x>0).mean()))
from scipy import stats
print('t-test total>0 p=%.3f ; spot>0 p=%.3f' % (stats.ttest_1samp(D.total,0).pvalue, stats.ttest_1samp(D.spot,0).pvalue))
print('worst 5:', D.sort_values('spot').head(5)[['pair','spot','carry']].round(4).to_string())
