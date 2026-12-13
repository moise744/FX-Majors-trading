"""MACRO-31: central-bank policy-rate CHANGE events across the widened universe (24 economies, 1999-2026): drift after the announcement.

Events: dates on which the BIS daily policy-rate series changes by >= 0.25pp (EUR = ECB). Direction = sign of the change. Currency strength vs EUR
(ECB fixing; for EUR events use vs USD). Forward window starts at the NEXT trading day's fixing (announcement-day move excluded, since fixing
timing differs across central banks): fwd = strength(t+1+h) - strength(t+1), h = 1, 5, 20 trading days.
PRE-REGISTERED expectations (stated before running):
  A. ALL events: continuation (hike -> currency keeps strengthening; underreaction), sign +.
  B. TURNING-POINT events (change opposes the previous change: first hike after cuts / first cut after hikes; bigger surprise): continuation, sign +, larger than A.
  C. CONTINUATION events (same direction as previous change): weaker or zero.
De-clustering: one event per currency per 20 trading days (first). Eras 1999-2007, 2008-2014, 2015-2020, 2021-2026. Block bootstrap by event (events independent
across currencies/time except crisis clustering: reported per-era)."""
import os, sys
import numpy as np, pandas as pd

ROOT = os.path.join(os.path.dirname(__file__), '..')
sys.path.insert(0, ROOT)
from engine.features.significance import block_bootstrap_mean

W = os.path.join(ROOT, 'data', 'macro_fundamental', 'wide')
fx = pd.read_csv(os.path.join(W, 'ecb_fx_wide_daily.csv'), index_col=0, parse_dates=True)
pol = pd.read_csv(os.path.join(W, 'bis_policy_wide_daily.csv'), index_col=0, parse_dates=True)
CUR = ['USD', 'GBP', 'JPY', 'CHF', 'CAD', 'AUD', 'NZD', 'NOK', 'SEK', 'PLN', 'CZK', 'HUF', 'RON', 'TRY', 'ZAR', 'MXN', 'BRL', 'INR', 'IDR', 'KRW', 'MYR', 'PHP', 'THB', 'ILS', 'EUR']
idx = fx.index
rows = []
for c in CUR:
    if c not in pol.columns:
        continue
    p = pol[c].dropna()
    p = p[~p.index.duplicated()]
    d = p.diff()
    ev = d[d.abs() >= 0.25]
    prev_sign = None
    last_i = -999
    if c == 'EUR':
        s = -np.log(fx['USD'])   # EUR strength vs USD proxy: EUR up when USD per EUR up -> use +log(USD per EUR)
        s = np.log(fx['USD'])
    else:
        s = -np.log(fx[c])       # currency strength vs EUR
    for dt, v in ev.items():
        sg = np.sign(v)
        turning = prev_sign is not None and sg != prev_sign
        prev_sign = sg
        i = idx.searchsorted(dt)
        if i >= len(idx) - 30 or i < 5:
            continue
        if i - last_i < 20:
            continue
        last_i = i
        r = {'d': idx[i], 'cur': c, 'sg': sg, 'turning': turning, 'mag': abs(v)}
        for h in [1, 5, 20]:
            r['f%d' % h] = sg * (s.iloc[i + 1 + h] - s.iloc[i + 1])
        rows.append(r)
E = pd.DataFrame(rows).set_index('d').sort_index()
E = E.dropna()
print('events (de-clustered): %d across %d currencies; turning points %d, continuations %d, hikes %d cuts %d' % (
    len(E), E.cur.nunique(), E.turning.sum(), (~E.turning).sum(), (E.sg > 0).sum(), (E.sg < 0).sum()))
ERAS = [('1999-2007', '1999-01-01', '2007-12-31'), ('2008-2014', '2008-01-01', '2014-12-31'), ('2015-2020', '2015-01-01', '2020-12-31'), ('2021-2026', '2021-01-01', '2026-12-31'), ('ALL', '1999-01-01', '2026-12-31')]
for grp, m in [('A ALL', E.index == E.index), ('B TURNING', E.turning.values), ('C CONTINUATION', ~E.turning.values)]:
    print(grp)
    for nm, lo, hi in ERAS:
        s = E[m].loc[lo:hi]
        if len(s) < 25:
            continue
        cells = []
        for h in [1, 5, 20]:
            x = s['f%d' % h].values
            r = block_bootstrap_mean(list(x), block_size=1, n_bootstrap=2000)
            cells.append('h%-2d %+.4f(p%.2f,hit%.2f)' % (h, x.mean(), r.p_value, (x > 0).mean()))
        print('   %-10s n=%4d ' % (nm, len(s)) + ' | '.join(cells), flush=True)
print('\nhikes vs cuts (ALL events), h=5 and h=20:')
for lab, m in [('HIKES', E.sg > 0), ('CUTS', E.sg < 0)]:
    print('  %s n=%d h5 %+.4f h20 %+.4f' % (lab, m.sum(), E[m]['f5'].mean(), E[m]['f20'].mean()))
print('by region G10 vs EM (turning points, h20):')
G10 = {'USD', 'GBP', 'JPY', 'CHF', 'CAD', 'AUD', 'NZD', 'NOK', 'SEK', 'EUR'}
for lab, m in [('G10', E.cur.isin(G10)), ('EM', ~E.cur.isin(G10))]:
    t = E[m & E.turning]
    print('  %s n=%d h20 %+.4f hit %.2f' % (lab, len(t), t['f20'].mean(), (t['f20'] > 0).mean()))
