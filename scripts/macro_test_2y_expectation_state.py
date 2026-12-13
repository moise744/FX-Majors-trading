"""MACRO-12: daily 2-year-yield expectation states (dimension 5, proper market-priced proxy for the expected policy path).

Currencies USD, EUR, GBP, JPY, CAD (10 pairs; CHF ends 2025-07, AUD/NZD unavailable). Dev 2015-20 / val 2021-25-06 / oos 2025-07+.
PRE-REGISTERED (before running):
  CONTEMP (sanity): 5-day change in 2y differential vs 5-day currency change: expected corr > 0 (validates timing/units).
  D20  = 20-trading-day change in 2y differential (X-Y);  expected sign POSITIVE (expectation shifts are followed = underreaction), h=5,20,60.
  L    = 2y differential level (X-Y);                      expected sign POSITIVE, h=20,60.
  Naive baselines on the same dates: A = sign(own 20d relative currency change) (momentum, +1 sign) and its negative (reversal);
  incremental test = D20-signed minus best-of-baseline is reported as D20 - A_mom and D20 - A_rev.
  Statistic: mean over pairs of sign(state)*fwd relative return (ECB fixings, log); weekly sampling; block bootstrap."""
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
BL = [('dev', '2015-01-01', '2020-12-31'), ('val', '2021-01-01', '2025-06-30'), ('oos', '2025-07-01', '2026-12-31'), ('all', '2015-01-01', '2026-12-31')]

# CONTEMP sanity
cs = []
for a, b in pairs:
    d = pd.DataFrame({'dy': (yl[a] - yl[b]).diff(5), 'dfx': (Yc[a] - Yc[b]).diff(5)}).dropna().iloc[::5]
    cs.append(d.corr().iloc[0, 1])
print('CONTEMP corr (5d 2y-diff change vs 5d FX change) per pair mean %+.3f, min %+.3f' % (np.mean(cs), np.min(cs)), flush=True)


def build(h, kind):
    cols = {}
    for a, b in pairs:
        rel = Yc[a] - Yc[b]
        fwd = rel.shift(-h) - rel
        diff = yl[a] - yl[b]
        if kind == 'D20':
            st = (diff - diff.shift(20)).shift(1)
        elif kind == 'L':
            st = diff.shift(1)
        elif kind == 'Amom':
            st = (rel - rel.shift(20)).shift(1)
        elif kind == 'Arev':
            st = -(rel - rel.shift(20)).shift(1)
        cols[a + b] = np.sign(st) * fwd
    return pd.DataFrame(cols).loc['2015-03-01':'2026-09-30'].mean(axis=1, skipna=True).dropna().iloc[::5]


out = []
for kind, hs in [('D20', [5, 20, 60]), ('L', [20, 60]), ('Amom', [20, 60])]:
    for h in hs:
        s_all = build(h, kind)
        cells = []
        for blk, lo, hi in BL:
            s = s_all.loc[lo:hi]
            res = block_bootstrap_mean(list(s.values), block_size=max(3, h // 5 + 1), n_bootstrap=2000)
            cells.append('%s %+.4f(p%.2f,h%.2f)' % (blk, s.mean(), res.p_value, (s > 0).mean()))
            out.append((kind, h, blk, len(s), s.mean(), (s > 0).mean(), res.p_value))
        print(kind, 'h=%d' % h, ' | '.join(cells), flush=True)
        if kind == 'D20':
            g = s_all.groupby(s_all.index.year).mean()
            print('   per-year', ' '.join('%d:%+.4f' % (a, b) for a, b in g.items()))
            base = build(h, 'Amom')
            dd = (s_all - base).dropna()
            print('   D20 - Amom (incremental over momentum):', ' | '.join('%s %+.4f' % (blk, dd.loc[lo:hi].mean()) for blk, lo, hi in BL))
pd.DataFrame(out, columns=['state', 'h', 'block', 'n', 'mean', 'hit', 'p']).to_csv(os.path.join(ROOT, 'reports', 'macro_fundamental', 'macro12_2y_results.csv'), index=False)
