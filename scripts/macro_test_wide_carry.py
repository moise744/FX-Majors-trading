"""MACRO-27: carry premium in the WIDENED universe (owner-approved 2026-09-26): G10 + EM, 25 currencies vs EUR.

PRE-REGISTERED before running (all variants reported, nothing tuned):
  Universe: every currency with an ECB fixing AND a BIS policy rate (SGD has no policy rate). Hard pegs/currency boards (DKK, HKD, BGN),
  ISK (capital controls), CNY (managed) excluded ex ante. A currency enters a month only with >= 12 months of history.
  Portfolio: monthly; sort by prior-month-end policy rate; long top tercile, short bottom tercile, equal weight, gross exposure 1.
  Return = spot change vs EUR + income (rate_i - rate_EUR)/12 - costs. Costs: turnover 3bp per unit (G10) / 15bp (EM); swap markup 0.5%/yr (G10) /
  1.5%/yr (EM) on gross exposure. Short-side availability of EM funding at retail brokers is NOT modelled (disclosed).
  Variants: ALL, G10-only, EM-only, ALL excluding TRY and BRL, ALL vol-targeted (5%, cap 3x, trailing 12m). Baseline = 8-currency majors (MACRO-18 style).
  Eras: 2000-07, 2008-14, 2015-20, 2021-26, post-2010, ALL. Held-out checks: leave-one-currency-out for the ALL variant."""
import os
import numpy as np, pandas as pd

ROOT = os.path.join(os.path.dirname(__file__), '..')
W = os.path.join(ROOT, 'data', 'macro_fundamental', 'wide')
fx = pd.read_csv(os.path.join(W, 'ecb_fx_wide_daily.csv'), index_col=0, parse_dates=True)
pol = pd.read_csv(os.path.join(W, 'bis_policy_wide_daily.csv'), index_col=0, parse_dates=True)
G10 = ['USD', 'EUR', 'GBP', 'JPY', 'CHF', 'CAD', 'AUD', 'NZD', 'NOK', 'SEK']
EM = ['PLN', 'CZK', 'HUF', 'RON', 'TRY', 'ZAR', 'MXN', 'BRL', 'INR', 'IDR', 'KRW', 'MYR', 'PHP', 'THB', 'ILS']
UNI = [c for c in G10 + EM if (c == 'EUR' or c in fx.columns) and c in pol.columns]
lvl = pd.DataFrame({c: (-np.log(fx[c]) if c != 'EUR' else pd.Series(0.0, index=fx.index)) for c in UNI}).resample('M').last()
pol = pol.ffill().resample('M').last().reindex(lvl.index).ffill()[UNI]
spot = lvl.shift(-1) - lvl
rate = pol.shift(1)
inc = rate.sub(rate['EUR'], axis=0) / 100.0 / 12.0
hist = lvl.notna().rolling(12).sum().shift(1) >= 12
COSTT = {c: (0.0003 if c in G10 else 0.0015) for c in UNI}
MARK = {c: (0.005 if c in G10 else 0.015) for c in UNI}


def run(members, drop=()):
    mem = [c for c in members if c in UNI and c not in drop]
    out, pw = {}, None
    for d in lvl.index:
        r = rate.loc[d, mem]
        ok = [c for c in mem if pd.notna(r[c]) and pd.notna(spot.loc[d, c]) and bool(hist.loc[d, c])]
        if len(ok) < 6:
            pw = None
            continue
        rk = r[ok].rank(method='first')
        k = max(2, int(round(len(ok) / 3)))
        w = pd.Series(0.0, index=UNI)
        w[rk.nlargest(k).index] = 0.5 / k
        w[rk.nsmallest(k).index] = -0.5 / k
        prev = pw if pw is not None else pd.Series(0.0, index=UNI)
        cost = sum(abs(w[c] - prev[c]) * COSTT[c] / 2 + abs(w[c]) * MARK[c] / 12 for c in UNI)
        out[d] = (w * spot.loc[d].fillna(0)).sum() + (w * inc.loc[d].fillna(0)).sum() - cost
        pw = w
    return pd.Series(out)


def st(x):
    x = x.dropna()
    if len(x) < 12:
        return 'n/a'
    eq = x.cumsum()
    return 'mean %+.2f%%/m t=%+.1f SR=%+.2f maxDD=%6.1f%% worst=%6.1f%% skew=%+.2f n=%d' % (x.mean() * 100, x.mean() / (x.std() / np.sqrt(len(x))), x.mean() / x.std() * np.sqrt(12), (eq - eq.cummax()).min() * 100, x.min() * 100, x.skew(), len(x))


print('universe (%d): %s' % (len(UNI), UNI))
res = {'ALL': run(UNI), 'G10 only': run(G10), 'EM only': run(EM + ['USD', 'EUR'] if False else EM), 'ALL ex TRY,BRL': run(UNI, ('TRY', 'BRL'))}
vol = res['ALL'].rolling(12).std().shift(1) * np.sqrt(12)
res['ALL vol-targeted 5%'] = res['ALL'] * (0.05 / vol).clip(upper=3.0)
ERAS = [('2000-2007', '2000-01-01', '2007-12-31'), ('2008-2014', '2008-01-01', '2014-12-31'), ('2015-2020', '2015-01-01', '2020-12-31'), ('2021-2026', '2021-01-01', '2026-12-31'), ('POST-2010', '2010-01-01', '2026-12-31'), ('ALL', '2000-01-01', '2026-12-31')]
for nm, lo, hi in ERAS:
    print(nm)
    for k, x in res.items():
        print('   %-20s' % k, st(x.loc[lo:hi]))
print('\nleave-one-currency-out (ALL variant, post-2010 mean %/m, t):')
base = res['ALL'].loc['2010':]
out = []
for c in UNI:
    if c == 'EUR':
        continue
    x = run(UNI, (c,)).loc['2010':]
    out.append((c, x.mean() * 100, x.mean() / (x.std() / np.sqrt(len(x)))))
print('  base %+.2f%%/m t=%+.1f | ' % (base.mean() * 100, base.mean() / (base.std() / np.sqrt(len(base)))) + ' '.join('%s:%+.2f(t%.1f)' % o for o in out))
res['ALL'].to_csv(os.path.join(ROOT, 'reports', 'macro_fundamental', 'macro27_wide_carry_monthly.csv'))
