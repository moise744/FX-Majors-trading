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
BL = [('dev', '2015-01-01', '2020-12-31'), ('val', '2021-01-01', '2025-06-30'), ('oos', '2025-07-01', '2026-12-31')]
for h in [20, 60]:
    S, D = {}, {}
    for a, b in pairs:
        rel = Yc[a] - Yc[b]
        diff = (yl[a] - yl[b]).shift(1)
        S[a + b] = np.sign(diff) * (rel.shift(-h) - rel)
        D[a + b] = diff.abs()
    S, D = pd.DataFrame(S).loc['2015-03-01':'2026-09-30'], pd.DataFrame(D).loc['2015-03-01':'2026-09-30']
    for name, mask in [('SMALL <1.5', D < 1.5), ('LARGE >=1.5', D >= 1.5), ('LARGE >=2.5', D >= 2.5)]:
        ser = S.where(mask).mean(axis=1).dropna().iloc[::5]
        cells = []
        for blk, lo, hi in BL:
            s = ser.loc[lo:hi]
            if len(s) < 15:
                cells.append('%s n=%d too few' % (blk, len(s)))
                continue
            res = block_bootstrap_mean(list(s.values), block_size=max(3, h // 5 + 1), n_bootstrap=2000)
            cells.append('%s %+.4f(p%.2f,h%.2f,n%d)' % (blk, s.mean(), res.p_value, (s > 0).mean(), len(s)))
        print('h=%d %-12s' % (h, name), ' | '.join(cells), flush=True)
        if name == 'LARGE >=1.5' and h == 60:
            g = ser.groupby(ser.index.year).mean()
            print('   per-year', ' '.join('%d:%+.4f' % (a, b) for a, b in g.items()))
