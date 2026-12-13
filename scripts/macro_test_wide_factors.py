"""(base of MACRO-28) MACRO-27: carry premium in the WIDENED universe (owner-approved 2026-09-26): G10 + EM, 25 currencies vs EUR.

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


reer = np.log(pd.read_csv(os.path.join(W, 'bis_reer_broad_monthly.csv'), index_col=0, parse_dates=True)).reindex(lvl.index)
SIG = {'CARRY': rate, 'MOM': lvl.shift(1) - lvl.shift(12), 'VALUE': -(reer - reer.shift(36)).shift(2).reindex(columns=UNI)}


def run_sig(sig, members, income=True, markup_scale=1.0, cost_scale=1.0):
    mem = [c for c in members if c in UNI]
    out, pw = {}, None
    for d in lvl.index:
        r = sig.loc[d].reindex(mem)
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
        cost = sum(abs(w[c] - prev[c]) * COSTT[c] * cost_scale / 2 + abs(w[c]) * MARK[c] * markup_scale / 12 for c in UNI)
        v = (w * spot.loc[d].fillna(0)).sum() - cost
        if income:
            v += (w * inc.loc[d].fillna(0)).sum()
        out[d] = v
        pw = w
    return pd.Series(out)


def st(x):
    x = x.dropna()
    if len(x) < 12:
        return 'n/a'
    eq = x.cumsum()
    return 'mean %+.2f%%/m t=%+.1f SR=%+.2f maxDD=%6.1f%% n=%d' % (x.mean() * 100, x.mean() / (x.std() / np.sqrt(len(x))), x.mean() / x.std() * np.sqrt(12), (eq - eq.cummax()).min() * 100, len(x))


ERAS = [('2000-2007', '2000-01-01', '2007-12-31'), ('2008-2014', '2008-01-01', '2014-12-31'), ('2015-2020', '2015-01-01', '2020-12-31'), ('2021-2026', '2021-01-01', '2026-12-31'), ('POST-2010', '2010-01-01', '2026-12-31'), ('ALL', '2000-01-01', '2026-12-31')]
print('MACRO-28a: carry cost sensitivity (ALL universe): markup scale 0 / 1 / 2 x pre-registered, turnover cost 1x')
for ms in [0.0, 1.0, 2.0]:
    x = run_sig(SIG['CARRY'], UNI, markup_scale=ms)
    print('  markup x%.0f  POST-2010 %s | ALL %s' % (ms, st(x.loc['2010':]), st(x)))
print('MACRO-28b: three factors in the WIDE universe (same cost model)')
F = {}
for k, sg in SIG.items():
    F[k] = run_sig(sg, UNI, income=(k == 'CARRY'))
F = pd.DataFrame(F).dropna()
F['STATIC3'] = F[['CARRY', 'MOM', 'VALUE']].mean(axis=1)
for nm, lo, hi in ERAS:
    print(nm)
    for k in F:
        print('   %-8s' % k, st(F[k].loc[lo:hi]))
G = {k: run_sig(sg, G10, income=(k == 'CARRY')) for k, sg in SIG.items() if k != 'VALUE'}
G['VALUE'] = run_sig(SIG['VALUE'].reindex(columns=UNI), G10, income=False)
G = pd.DataFrame(G).dropna(); G['STATIC3'] = G[['CARRY', 'MOM', 'VALUE']].mean(axis=1)
print('G10-only static 3-factor (same construction, terciles of 10):')
for nm, lo, hi in ERAS:
    print('  %-10s' % nm, st(G['STATIC3'].loc[lo:hi]))
