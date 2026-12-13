"""MACRO-24: NEW hypothesis registered after seeing MACRO-23 (disclosed), tested on data MACRO-23 never saw.

MACRO-23 (pre-registered POSITIVE sign) found the opposite: relatively hawkish priced policy path E = (2y - policy)_X - (2y - policy)_Y was followed by
UNDERperformance (h60: dev -0.59% hit .37, val -0.12%, oos -0.53% hit .38). This script registers the reversed sign as a new hypothesis
H-24: 'a relatively hawkish priced path is over-extended and mean-reverts', i.e. signed = -sign(E) * fwd > 0.  FRESH data for H-24:
  (1) 2005-01..2014-12 (10 years, USD, EUR[from 2004-09], GBP, JPY, CAD, CHF; MACRO-23 used 2015+ only),
  (2) held-out currency CHF over 2015..2025-07 (pairs containing CHF; not in MACRO-23's currency set).
  Also 2015-2026 for the original six for reference. h = 20, 60; weekly sampling; baseline = momentum sign(own 60d relative move) reported.
  Rule fixed: no threshold, no tuning; credible only if positive in (1) AND (2) with hit >50%."""
import os, sys, itertools
import numpy as np, pandas as pd

ROOT = os.path.join(os.path.dirname(__file__), '..')
sys.path.insert(0, ROOT)
from engine.features.significance import block_bootstrap_mean

ecb = pd.read_csv(os.path.join(ROOT, 'data', 'macro_fundamental', 'ecb_fx_daily.csv'), index_col=0, parse_dates=True)
yl = pd.read_csv(os.path.join(ROOT, 'data', 'macro_fundamental', 'yields_2y_daily_long.csv'), index_col=0, parse_dates=True)
_a = pd.read_csv(os.path.join(ROOT, 'data', 'macro_fundamental', 'bis_policy_rates_daily.csv'), index_col=0, parse_dates=True)
_b = pd.read_csv(os.path.join(ROOT, 'data', 'macro_fundamental', 'bis_policy_rates_daily_dbnomics.csv'), index_col=0, parse_dates=True)
pol = _a.combine_first(_b).ffill().reindex(ecb.index, method='ffill')
CUR6 = ['USD', 'EUR', 'GBP', 'JPY', 'CAD', 'CHF']
Yc = pd.DataFrame({c: (-np.log(ecb[c]) if c != 'EUR' else pd.Series(0.0, index=ecb.index)) for c in CUR6})
yl = yl[CUR6].reindex(ecb.index, method='ffill', limit=5)
E = yl - pol[CUR6]


def run(pairs, h, lo, hi, mom=False):
    cols = {}
    for a, b in pairs:
        rel = Yc[a] - Yc[b]
        f = rel.shift(-h) - rel
        if mom:
            cols[a + b] = np.sign(rel - rel.shift(60)).shift(1) * f
        else:
            cols[a + b] = -np.sign((E[a] - E[b]).shift(1)) * f
    d = pd.DataFrame(cols).loc[lo:hi].mean(axis=1).dropna().iloc[::5]
    return d


allp = list(itertools.combinations(CUR6, 2))
nochf = [p for p in allp if 'CHF' not in p]
chfp = [p for p in allp if 'CHF' in p]
SETS = [('FRESH 2005-2014, 5 ccy ex-CHF', nochf, '2005-01-01', '2014-12-31'),
        ('FRESH 2005-2014, all 6 incl CHF', allp, '2005-01-01', '2014-12-31'),
        ('HELD-OUT CHF pairs 2015-2025-07', chfp, '2015-01-01', '2025-07-15'),
        ('ref 2015-2026 ex-CHF', nochf, '2015-01-01', '2026-09-15')]
for h in [20, 60]:
    for nm, pr, lo, hi in SETS:
        s = run(pr, h, lo, hi)
        m = run(pr, h, lo, hi, mom=True)
        r = block_bootstrap_mean(list(s.values), block_size=max(3, h // 5 + 1), n_bootstrap=3000)
        print('h=%d %-34s n=%3d  H-24 %+.4f (p%.2f, hit %.2f) | mom-baseline %+.4f' % (h, nm, len(s), s.mean(), r.p_value, (s > 0).mean(), m.mean()), flush=True)
    s = run(nochf, h, '2005-01-01', '2014-12-31')
    g = s.groupby(s.index.year).mean()
    print('   per-year fresh (ex-CHF) h=%d:' % h, ' '.join('%d:%+.4f' % (a, b) for a, b in g.items()))
