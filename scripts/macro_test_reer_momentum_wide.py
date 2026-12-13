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
"""
MACRO-29 (NEW hypothesis registered AFTER seeing MACRO-28b's wide-universe VALUE result, disclosed): 'REER momentum' = long the currencies with the
HIGHEST 36-month real effective appreciation, short the lowest (the reverse of value), monthly terciles, same cost model, no income leg.
Independent-subset checks fixed now: (1) split the 24 non-EUR currencies into two halves by alphabetical order (A: odd positions, B: even), (2) EM-only vs G10-only,
(3) lookbacks 24 and 48 months (neighbours of 36), (4) per-era and per-year, (5) cost sensitivity (turnover x0/x1/x2).
Credible only if positive in BOTH halves, in EM, and in all four eras; otherwise NULL. No fresh time period exists (same 2000-2026 sample): flagged watch item at best."""
def reer_mom(L):
    return (reer - reer.shift(L)).shift(2).reindex(columns=UNI)


ERAS2 = ERAS
alpha = sorted([c for c in UNI if c != 'EUR'])
halfA, halfB = alpha[0::2] + ['EUR'], alpha[1::2] + ['EUR']
print('universe halves: A=%s | B=%s' % (alpha[0::2], alpha[1::2]))
runs = {}
runs['ALL 36m'] = run_sig(reer_mom(36), UNI, income=False)
runs['half A 36m'] = run_sig(reer_mom(36), halfA, income=False)
runs['half B 36m'] = run_sig(reer_mom(36), halfB, income=False)
runs['EM-only 36m'] = run_sig(reer_mom(36), EM, income=False)
runs['G10-only 36m'] = run_sig(reer_mom(36), G10, income=False)
runs['ALL 24m'] = run_sig(reer_mom(24), UNI, income=False)
runs['ALL 48m'] = run_sig(reer_mom(48), UNI, income=False)
runs['ALL 36m cost x0'] = run_sig(reer_mom(36), UNI, income=False, markup_scale=0, cost_scale=0)
runs['ALL 36m cost x2'] = run_sig(reer_mom(36), UNI, income=False, markup_scale=2, cost_scale=2)
for nm, lo, hi in ERAS2:
    print(nm)
    for k, x in runs.items():
        print('   %-16s' % k, st(x.loc[lo:hi]))
x = runs['ALL 36m']
g = x.groupby(x.index.year).mean() * 100
print('per-year ALL 36m (%/m):', ' '.join('%d:%+.2f' % (a, b) for a, b in g.items()))
