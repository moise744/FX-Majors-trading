"""MACRO-23: market-implied expected policy path = (2y government yield - current policy rate), relative (X - Y).  Daily, primary sources.

Idea (an OIS-free proxy for 'rate expectations vs current policy'): if 2y yield exceeds the policy rate the market prices hikes; below, cuts.
PRE-REGISTERED (before running): state E = (2y - policy)_X - (2y - policy)_Y, prior-day, expected sign POSITIVE (underreaction: currencies whose
priced path is relatively hawkish keep appreciating); reversal alternative stated. Combined 'total carry' state T = E + (policy_X - policy_Y)
= 2y differential (already MACRO-13: unstable) is NOT retested. Horizons 20, 60 trading days; weekly sampling; currencies USD,EUR,GBP,JPY,CAD,AUD
(CHF ends 2025-07 and NZD unavailable). Blocks dev 2015-20 / val 2021-25-06 / oos 2025-07+.
Naive baseline on the same dates: own 60d relative currency change (momentum, sign +) reported for incremental comparison."""
import os, sys, itertools
import numpy as np, pandas as pd

ROOT = os.path.join(os.path.dirname(__file__), '..')
sys.path.insert(0, ROOT)
from engine.features.significance import block_bootstrap_mean

ecb = pd.read_csv(os.path.join(ROOT, 'data', 'macro_fundamental', 'ecb_fx_daily.csv'), index_col=0, parse_dates=True)
yl = pd.read_csv(os.path.join(ROOT, 'data', 'macro_fundamental', 'yields_2y_daily.csv'), index_col=0, parse_dates=True)
_a = pd.read_csv(os.path.join(ROOT, 'data', 'macro_fundamental', 'bis_policy_rates_daily.csv'), index_col=0, parse_dates=True)
_b = pd.read_csv(os.path.join(ROOT, 'data', 'macro_fundamental', 'bis_policy_rates_daily_dbnomics.csv'), index_col=0, parse_dates=True)
pol = _a.combine_first(_b).ffill().reindex(ecb.index, method='ffill')
CUR = ['USD', 'EUR', 'GBP', 'JPY', 'CAD', 'AUD']
Yc = pd.DataFrame({c: (-np.log(ecb[c]) if c != 'EUR' else pd.Series(0.0, index=ecb.index)) for c in CUR})
yl = yl[CUR].reindex(ecb.index, method='ffill', limit=5)
E = (yl - pol[CUR])          # priced path per currency (pp)
pairs = list(itertools.combinations(CUR, 2))
BL = [('dev', '2015-01-01', '2020-12-31'), ('val', '2021-01-01', '2025-06-30'), ('oos', '2025-07-01', '2026-12-31'), ('all', '2015-01-01', '2026-12-31')]
print('mean priced path (2y - policy) by currency, pp:', E.loc['2015':].mean().round(2).to_dict())
for h in [20, 60]:
    S, M = {}, {}
    for a, b in pairs:
        rel = Yc[a] - Yc[b]
        f = rel.shift(-h) - rel
        st = (E[a] - E[b]).shift(1)
        S[a + b] = np.sign(st) * f
        M[a + b] = np.sign(rel - rel.shift(60)).shift(1) * f
    S = pd.DataFrame(S).loc['2015-06-01':'2026-09-15'].mean(axis=1).dropna().iloc[::5]
    M = pd.DataFrame(M).loc['2015-06-01':'2026-09-15'].mean(axis=1).dropna().iloc[::5]
    for nm, ser in [('E priced-path', S), ('mom baseline', M)]:
        cells = []
        for b, lo, hi in BL:
            s = ser.loc[lo:hi]
            r = block_bootstrap_mean(list(s.values), block_size=max(3, h // 5 + 1), n_bootstrap=2000)
            cells.append('%s %+.4f(p%.2f,h%.2f)' % (b, s.mean(), r.p_value, (s > 0).mean()))
        print('h=%d %-14s' % (h, nm), ' | '.join(cells), flush=True)
    g = S.groupby(S.index.year).mean()
    print('   per-year E', ' '.join('%d:%+.4f' % (a, b) for a, b in g.items()))
